#!/usr/bin/env python3
# 取り込みの設定 chars（文字単位・U1315）の試験。既定（キー無し・false）は従来どおりで、true の時だけ1文字ずつに分かれることを確かめる。
# {"責務":{"CharDefaultTest":"既定の取り込みが従来と同じ結果になり、chars=true の時だけ文字単位になり、値の誤りは ValueError になることを確かめる"},
#  "処理":["一時ファイルに小さな行を書く","容量の確認は空きを十分にして通す","既定・false・true・不正な値の結果を比べる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに一時ファイルを作るだけ"}}
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import datasets  # noqa: E402
import linear_text  # noqa: E402
import char_split  # noqa: E402

# 十分な空きを返す（容量確認で止めないため）
FREE = 10**12
# 試験用の行（ラベル<TAB>文）。日本語と絵文字を含む
LINES = "a\t今日は良い天気です\nb\tgood 🙂 morning\n"


class CharDefaultTest(unittest.TestCase):
    # {"責務":{"CharDefaultTest":"取り込みの設定 chars の既定・真・不正な値の振る舞いを確かめる"},
    #  "処理":["既定の結果を、ファイルの行を直接分けた期待値と比べる","chars=true の時の分割と連結の往復を見る","不正な値で ValueError を見る"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに作るだけ"}}

    def _make_file(self, d):
        # 試験用の行ファイルを作り、そのパスを返す
        p = Path(d, "rows.tsv")
        p.write_text(LINES, encoding="utf-8")
        return str(p)

    def _read(self, path, *args):
        # 十分な空きの下で read_rows を呼ぶ
        with mock.patch("user_profile.read_free_bytes", return_value=FREE):
            return linear_text.read_rows(path, *args)

    def test_default_matches_plain_line_split(self):
        # キー無し・None・空の辞書・chars=false は、どれも従来どおり（ラベルと文の組）になる
        with tempfile.TemporaryDirectory() as d:
            path = self._make_file(d)
            expected = [("a", "今日は良い天気です"), ("b", "good 🙂 morning")]
            self.assertEqual(self._read(path), expected)
            self.assertEqual(self._read(path, None), expected)
            self.assertEqual(self._read(path, {}), expected)
            self.assertEqual(self._read(path, {"chars": False}), expected)

    def test_default_is_unchanged_from_original_reader(self):
        # 既定の結果は、従来の読み方（datasets.open_dataset の行をタブで分ける）と同じ
        with tempfile.TemporaryDirectory() as d:
            path = self._make_file(d)
            with datasets.open_dataset(path) as f:
                lines = [ln.rstrip("\n") for ln in f if ln.strip()]
            legacy = [tuple(ln.split("\t", 1)) for ln in lines]
            self.assertEqual(self._read(path), legacy)

    def test_chars_true_splits_each_text_into_characters(self):
        # chars=true の時だけ、文が1文字ずつの列になる（ラベルはそのまま）
        with tempfile.TemporaryDirectory() as d:
            path = self._make_file(d)
            rows = self._read(path, {"chars": True})
            self.assertEqual(rows[0], ("a", ["今", "日", "は", "良", "い", "天", "気", "で", "す"]))
            self.assertEqual(rows[1][0], "b")
            self.assertEqual(rows[1][1][:3], ["g", "o", "o"])
            self.assertIn("🙂", rows[1][1])

    def test_chars_true_joins_back_to_original(self):
        # chars=true の列を join_chars で連結すると、既定の文に戻る
        with tempfile.TemporaryDirectory() as d:
            path = self._make_file(d)
            default_rows = self._read(path)
            char_rows = self._read(path, {"chars": True})
            for (l1, t1), (l2, chars) in zip(default_rows, char_rows):
                self.assertEqual(l1, l2)
                self.assertEqual(char_split.join_chars(chars), t1)

    def test_non_bool_chars_raises_value_error(self):
        # chars が真偽値でない時は ValueError（読み込みも容量確認もしない）
        with tempfile.TemporaryDirectory() as d:
            path = self._make_file(d)
            for bad in ["true", 1, 0, None, ["chars"]]:
                with self.subTest(value=bad):
                    with mock.patch.object(datasets, "open_dataset") as op:
                        with self.assertRaises(ValueError):
                            linear_text.read_rows(path, {"chars": bad})
                    op.assert_not_called()

    def test_non_dict_options_raises_value_error(self):
        # 設定が辞書でない時は ValueError
        with tempfile.TemporaryDirectory() as d:
            path = self._make_file(d)
            with self.assertRaises(ValueError):
                linear_text.read_rows(path, ["chars"])


if __name__ == "__main__":
    unittest.main()
