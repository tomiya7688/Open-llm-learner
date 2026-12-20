"""corpus_dedupe の単体試験。

空・重複なし・重複あり・空白行・不正入力・順序保持を確かめる。
標準ライブラリの unittest だけを使う。
"""

import unittest

from corpus_dedupe import dedupe_lines


class DedupeLinesTest(unittest.TestCase):
    # 空の入力からは空の list が返ることを確かめる。
    def test_空の入力は空のlistを返す(self):
        self.assertEqual(dedupe_lines([]), [])
        self.assertEqual(dedupe_lines(()), [])

    # 重複が無ければ、入力の内容と順序がそのまま残ることを確かめる。
    def test_重複が無ければ全行をそのまま返す(self):
        lines = ["彼は、来た。", "私は、行く。", "終わる。"]
        self.assertEqual(dedupe_lines(lines), lines)

    # 同じ行の 2 回目以降が捨てられ、先に出た位置の行が残ることを確かめる。
    def test_重複は先に出た行を残して後の行を捨てる(self):
        lines = ["A。", "B。", "A。", "C。", "B。", "A。"]
        self.assertEqual(dedupe_lines(lines), ["A。", "B。", "C。"])

    # 空文字・空白・タブだけの行は除かれ、内容のある行は残ることを確かめる。
    def test_空白だけの行は除く(self):
        lines = ["", "   ", "\t", "A。", " \u3000 ", "B。"]
        self.assertEqual(dedupe_lines(lines), ["A。", "B。"])

    # 空白の違いだけの行は別の行として扱い、内容は変えないことを確かめる。
    def test_前後の空白は除かず完全一致で比べる(self):
        lines = ["A。", "A。 ", "A。"]
        self.assertEqual(dedupe_lines(lines), ["A。", "A。 "])

    # 同じ入力なら同じ出力になり、入力の list が変わらないことを確かめる。
    def test_決定的で入力を変更しない(self):
        lines = ["X。", "Y。", "X。"]
        original = list(lines)
        first = dedupe_lines(lines)
        second = dedupe_lines(lines)
        self.assertEqual(first, second)
        self.assertEqual(lines, original)

    # list でも tuple でもない入力は ValueError になることを確かめる。
    def test_listかtupleでない入力はValueError(self):
        for bad in ("A。", None, 3, {"A。"}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    dedupe_lines(bad)

    # 要素が str でない場合は ValueError になることを確かめる。
    def test_要素がstrでなければValueError(self):
        for bad in (["A。", None], ["A。", 1], [b"A"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    dedupe_lines(bad)


if __name__ == "__main__":
    unittest.main()
