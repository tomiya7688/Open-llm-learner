#!/usr/bin/env python3
# 取り込み前の容量確認（U1303）の試験。空きが十分なら収まり、足りない時は取り込まず不足量を返し、
# ちょうど同じ量なら収まり、空きが取れない時は安全側（取り込まない）に倒れることを確かめる。
# {"責務":{"ImportCapacityTest":"推定の必要容量と空きの比較、取り込み元・空きが読めない時の安全側を確かめる"},
#  "処理":["一時フォルダにファイルを置き、推定の大きさを求める","user_profile.read_free_bytes を mock で差し替え、空きを決める","収まる・足りない・同じ量・空きが取れない場合の返り値を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import math
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import import_capacity as ic


class ImportCapacityTest(unittest.TestCase):
    # {"責務":{"ImportCapacityTest":"取り込み前の容量確認の試験"},"処理":["各試験で一時フォルダを作る"],"引数":[],"戻り値":[],"副作用":{}}

    def test_enough_space_fits(self):
        # 空きが必要量より十分多ければ収まり、不足は 0
        r = ic.judge_capacity(1000, 5000)
        self.assertTrue(r["fits"])
        self.assertEqual(r["shortfall_bytes"], 0)
        self.assertIn("推定", r["reason"])

    def test_short_space_stops_with_shortfall(self):
        # 足りない時は取り込まず、不足の量と理由（推定である旨）を返す
        r = ic.judge_capacity(5000, 1200)
        self.assertFalse(r["fits"])
        self.assertEqual(r["shortfall_bytes"], 3800)
        self.assertIn("3800", r["reason"])
        self.assertIn("推定", r["reason"])

    def test_exactly_equal_fits(self):
        # ちょうど同じ量は収まると返る
        r = ic.judge_capacity(4096, 4096)
        self.assertTrue(r["fits"])
        self.assertEqual(r["shortfall_bytes"], 0)

    def test_unknown_free_space_is_unsafe(self):
        # 空きが取れない（None・真偽値・文字列）時は安全側で取り込まない
        for free in (None, True, "100", 1.5):
            r = ic.judge_capacity(10, free)
            self.assertFalse(r["fits"])
            self.assertIsNone(r["free_bytes"])
            self.assertIn("安全側", r["reason"])

    def test_estimate_file_size_with_margin(self):
        # ファイルは大きさに余裕係数を掛けて切り上げた推定を返す
        with tempfile.TemporaryDirectory() as d:
            p = Path(d, "a.txt")
            p.write_bytes(b"x" * 1000)
            self.assertEqual(ic.estimate_import_bytes(str(p)), math.ceil(1000 * ic.IMPORT_SIZE_MARGIN))

    def test_estimate_folder_counts_only_accepted_files(self):
        # フォルダは学習に使えるファイルの大きさと区切りの改行を合計する（対象外の拡張子は数えない）
        with tempfile.TemporaryDirectory() as d:
            Path(d, "a.txt").write_bytes(b"x" * 100)
            Path(d, "b.txt").write_bytes(b"y" * 200)
            Path(d, "pic.png").write_bytes(b"z" * 5000)
            expected = math.ceil((100 + 200 + 2) * ic.IMPORT_SIZE_MARGIN)
            self.assertEqual(ic.estimate_import_bytes(d), expected)

    def test_check_fits_when_space_is_enough(self):
        # 保存先の空きが十分なら、取り込みを続けてよいと返る
        with tempfile.TemporaryDirectory() as d:
            p = Path(d, "a.txt")
            p.write_bytes(b"x" * 100)
            with mock.patch.object(ic.user_profile, "read_free_bytes", return_value=10**6):
                r = ic.check_import_capacity(str(p), d)
            self.assertTrue(r["fits"])
            self.assertEqual(r["free_bytes"], 10**6)

    def test_check_stops_and_reports_shortfall_without_import(self):
        # 空きが足りない時は取り込み（open_dataset）を呼ばず、不足量を返す
        with tempfile.TemporaryDirectory() as d:
            p = Path(d, "a.txt")
            p.write_bytes(b"x" * 1000)
            need = ic.estimate_import_bytes(str(p))
            with mock.patch.object(ic.user_profile, "read_free_bytes", return_value=need - 7), \
                    mock.patch.object(ic.datasets, "open_dataset") as op:
                r = ic.check_import_capacity(str(p), d)
            op.assert_not_called()
            self.assertFalse(r["fits"])
            self.assertEqual(r["shortfall_bytes"], 7)

    def test_check_exactly_equal_space_fits(self):
        # 保存先の空きがちょうど推定量と同じなら収まる
        with tempfile.TemporaryDirectory() as d:
            p = Path(d, "a.txt")
            p.write_bytes(b"x" * 500)
            need = ic.estimate_import_bytes(str(p))
            with mock.patch.object(ic.user_profile, "read_free_bytes", return_value=need):
                r = ic.check_import_capacity(str(p), d)
            self.assertTrue(r["fits"])
            self.assertEqual(r["shortfall_bytes"], 0)

    def test_check_unreadable_free_space_is_unsafe(self):
        # 空きが読めない（None）時は、取り込まずに止める
        with tempfile.TemporaryDirectory() as d:
            p = Path(d, "a.txt")
            p.write_bytes(b"x" * 10)
            with mock.patch.object(ic.user_profile, "read_free_bytes", return_value=None):
                r = ic.check_import_capacity(str(p), d)
            self.assertFalse(r["fits"])

    def test_check_missing_source_does_not_raise(self):
        # 取り込み元が無い時は例外にせず、取り込まない結果を返す
        r = ic.check_import_capacity("/no/such/path/xyz.txt", tempfile.gettempdir())
        self.assertFalse(r["fits"])
        self.assertIn("安全側", r["reason"])


if __name__ == "__main__":
    unittest.main()
