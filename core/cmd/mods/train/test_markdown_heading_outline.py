#!/usr/bin/env python3
# markdown_heading_outline の試験（正常・壊れた入力・空の入力）。標準ライブラリの unittest のみ使う。

import unittest

from markdown_heading_outline import markdown_heading_outline


class TestMarkdownHeadingOutline(unittest.TestCase):
    # 正常: 階層が順に続く見出しは、飛びが無い
    def test_normal_outline(self):
        r = markdown_heading_outline("# A\n## B\n### C\n## D")
        self.assertEqual([o["階層"] for o in r["outline"]], [1, 2, 3, 2])
        self.assertEqual(r["outline"][1]["見出し"], "B")
        self.assertEqual(r["skipped"], [])

    # 壊れた入力: 2 段以上深くなった見出しを飛びとして返す。コードフェンスの中は見出しにしない
    def test_broken_skip_detected(self):
        r = markdown_heading_outline("# A\n### C\n```\n# code\n```\n##### E")
        self.assertEqual([o["行"] for o in r["outline"]], [1, 2, 6])
        self.assertEqual(r["skipped"], [{"行": 2, "前の階層": 1, "階層": 3}, {"行": 6, "前の階層": 3, "階層": 5}])

    # 正常: 見出しの無い文章は、outline も skipped も空になる
    def test_no_heading(self):
        r = markdown_heading_outline("本文だけの文章です。")
        self.assertEqual(r, {"outline": [], "skipped": []})

    # 空の入力: 空文字列と空白だけの文字列は ValueError
    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            markdown_heading_outline("")
        with self.assertRaises(ValueError):
            markdown_heading_outline("\n\n")

    # 型の誤り: 文字列でなければ TypeError
    def test_non_string_raises(self):
        with self.assertRaises(TypeError):
            markdown_heading_outline(None)


if __name__ == "__main__":
    unittest.main()
