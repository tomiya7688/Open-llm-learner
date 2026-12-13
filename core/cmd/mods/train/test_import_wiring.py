import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

# 取り込みの入口（linear_text.read_rows）に、容量確認（U1303）が繋がっていることを確かめる（U1313）
import datasets
import import_capacity as ic
import linear_text


class ImportWiringTest(unittest.TestCase):
    # {"責務":{"ImportWiringTest":"取り込みの入口で容量確認が働き、足りない時は取り込みを行わず、収まる時は従来どおり取り込むことを確かめる"}}

    def _make_rows_file(self, d):
        # 1 行「ラベル<TAB>文」の小さなデータを作り、そのパスを返す
        p = Path(d, "rows.tsv")
        p.write_text("a\thello world\nb\tgood morning\n", encoding="utf-8")
        return str(p)

    def test_short_space_stops_import_and_reports_reason(self):
        # 空きが足りない時は取り込み（open_dataset）を呼ばず、理由と不足量を含む ValueError を返す
        with tempfile.TemporaryDirectory() as d:
            path = self._make_rows_file(d)
            need = ic.estimate_import_bytes(path)
            with mock.patch("user_profile.read_free_bytes", return_value=need - 5), \
                    mock.patch.object(datasets, "open_dataset") as op:
                with self.assertRaises(ValueError) as cm:
                    linear_text.read_rows(path)
            op.assert_not_called()
            msg = str(cm.exception)
            self.assertIn("取り込みを止めました", msg)
            self.assertIn("推定", msg)
            self.assertIn("不足 5 バイト", msg)

    def test_unknown_free_space_stops_import(self):
        # 空きが読めない（None）時は、安全側で取り込みを止める
        with tempfile.TemporaryDirectory() as d:
            path = self._make_rows_file(d)
            with mock.patch("user_profile.read_free_bytes", return_value=None), \
                    mock.patch.object(datasets, "open_dataset") as op:
                with self.assertRaises(ValueError):
                    linear_text.read_rows(path)
            op.assert_not_called()

    def test_enough_space_imports_as_before(self):
        # 空きが十分なら、従来どおり取り込んで行の一覧を返す
        with tempfile.TemporaryDirectory() as d:
            path = self._make_rows_file(d)
            with mock.patch("user_profile.read_free_bytes", return_value=10**9):
                rows = linear_text.read_rows(path)
            self.assertEqual(rows, [("a", "hello world"), ("b", "good morning")])

    def test_exactly_equal_space_imports(self):
        # 空きがちょうど推定量と同じなら収まり、取り込みが行われる
        with tempfile.TemporaryDirectory() as d:
            path = self._make_rows_file(d)
            need = ic.estimate_import_bytes(path)
            with mock.patch("user_profile.read_free_bytes", return_value=need):
                rows = linear_text.read_rows(path)
            self.assertEqual(len(rows), 2)

    def test_storage_is_checked_at_source_folder(self):
        # 保存先は取り込み元と同じフォルダとして空きを読む（配線の場所の確認）
        with tempfile.TemporaryDirectory() as d:
            path = self._make_rows_file(d)
            with mock.patch("user_profile.read_free_bytes", return_value=10**9) as rf:
                linear_text.read_rows(path)
            rf.assert_called_once_with(os.path.dirname(os.path.abspath(path)))


if __name__ == "__main__":
    unittest.main()
