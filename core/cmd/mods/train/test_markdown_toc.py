# markdown_toc（U3105）の単体試験。標準ライブラリの unittest だけを使う。
# {"責務":{"MarkdownTocTest":"build_toc の見出し・アンカー・目次文字列・拒否を確かめる"},
#  "処理":["見出しの段と文字を確かめる","コードブロックの中を除くことを確かめる","アンカーの作り方と重複番号を確かめる","不正な入力の拒否を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}

import unittest

from markdown_toc import build_toc


# {"責務":{"MarkdownTocTest":"build_toc の振る舞いを検査する"},
#  "処理":["見出しの抽出・アンカー・目次文字列・拒否の各テストを実行する"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
class MarkdownTocTest(unittest.TestCase):

    # 見出しの段と文字を一覧に入れ、目次の字下げを確かめる
    def test_levels_and_toc_text(self):
        entries, toc = build_toc("# はじめに\n## 目的\n### 細部\n")
        self.assertEqual(entries, [
            {"level": 1, "title": "はじめに", "anchor": "はじめに"},
            {"level": 2, "title": "目的", "anchor": "目的"},
            {"level": 3, "title": "細部", "anchor": "細部"},
        ])
        self.assertEqual(toc, "- [はじめに](#はじめに)\n  - [目的](#目的)\n    - [細部](#細部)")

    # 空白を含む見出しのアンカーは小文字化し、空白を - に置き換えることを確かめる
    def test_anchor_lowercase_and_spaces(self):
        entries, _ = build_toc("# Hello World\n")
        self.assertEqual(entries[0]["anchor"], "hello-world")

    # 記号は取り除き、ひらがな・カタカナ・漢字・英数字と - は残すことを確かめる
    def test_anchor_strips_symbols(self):
        entries, _ = build_toc("## 第1章: カタカナ・ひらがな!(テスト)\n")
        self.assertEqual(entries[0]["anchor"], "第1章-カタカナひらがなテスト")

    # 前後の空白は無視し、見出しの文字も前後の空白を除いたものになることを確かめる
    def test_surrounding_spaces_ignored(self):
        entries, _ = build_toc("   #   前後の空白   \n")
        self.assertEqual(entries, [{"level": 1, "title": "前後の空白", "anchor": "前後の空白"}])

    # # の後に空白がない行、# が 7 個以上の行、空の見出しは見出しにしないことを確かめる
    def test_not_headings(self):
        entries, toc = build_toc("#見出しではない\n####### 七個\n#\n本文\n")
        self.assertEqual(entries, [])
        self.assertEqual(toc, "")

    # コードブロックの中の行は見出しにしないことを確かめる
    def test_code_fence_is_skipped(self):
        md = "# 本物\n```\n# 偽物\n## 偽物2\n```\n## 後の見出し\n"
        entries, toc = build_toc(md)
        self.assertEqual([e["title"] for e in entries], ["本物", "後の見出し"])
        self.assertEqual(toc, "- [本物](#本物)\n  - [後の見出し](#後の見出し)")

    # 同じアンカーが重なると -1, -2 の番号が付くことを確かめる
    def test_duplicate_anchors_get_numbers(self):
        entries, toc = build_toc("# 概要\n## 概要\n## 概要\n")
        self.assertEqual([e["anchor"] for e in entries], ["概要", "概要-1", "概要-2"])
        self.assertEqual(toc, "- [概要](#概要)\n  - [概要](#概要-1)\n  - [概要](#概要-2)")

    # 番号付きの名前が後から来ても、既に使われた名前とは重ならないことを確かめる
    def test_duplicate_does_not_collide_with_literal_name(self):
        entries, _ = build_toc("# a-1\n# a\n# a\n")
        anchors = [e["anchor"] for e in entries]
        self.assertEqual(len(anchors), len(set(anchors)))
        self.assertEqual(anchors[0], "a-1")

    # 見出しが無い入力は空の一覧と空の目次になることを確かめる
    def test_no_headings(self):
        self.assertEqual(build_toc(""), ([], ""))
        self.assertEqual(build_toc("本文だけ\n"), ([], ""))

    # 文字列でない入力は ValueError になることを確かめる
    def test_rejects_non_string(self):
        for bad in (None, 1, b"# x", ["# x"]):
            with self.assertRaises(ValueError, msg=repr(bad)):
                build_toc(bad)


    # # の後が空白だけの行は見出しにせず、次の正しい見出しだけを残すことを確かめる
    def test_heading_with_only_spaces_is_skipped(self):
        entries, toc = build_toc("# \n##   \n### 次\n")
        self.assertEqual(entries, [{"level": 3, "title": "次", "anchor": "次"}])
        # 段 3 は字下げが 2 段ぶん（4 文字）になる
        self.assertEqual(toc, "    - [次](#次)")

    # 言語名つきの ``` の区間の中も見出しにしないことを確かめる
    def test_fence_with_info_string_is_skipped(self):
        entries, _ = build_toc("```python\n# 中\n```\n# 外\n")
        self.assertEqual([e["title"] for e in entries], ["外"])

    # 同じ見出しが 3 回並ぶと、基本名・-1・-2 の順にアンカーが付くことを確かめる
    def test_three_same_headings_numbered(self):
        entries, _ = build_toc("# a\n# a\n# a\n")
        self.assertEqual([e["anchor"] for e in entries], ["a", "a-1", "a-2"])


if __name__ == "__main__":
    unittest.main()
