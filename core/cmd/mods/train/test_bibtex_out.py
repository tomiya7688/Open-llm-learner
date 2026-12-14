# 文献の引用形式（BibTeX）の試験（U2004）。
# {"責務":{"module":"to_bibtex の基本出力、著者の並び、key の検査、エスケープ、空の一覧を確かめる"},
#  "処理":["基本の出力を確かめる","著者を and で区切ることを確かめる","key の不正を ValueError で拒否することを確かめる","本文の波括弧と改行のエスケープを確かめる","空の一覧で空文字列になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{},"エラー":{}}

import unittest

from bibtex_out import to_bibtex


# {"責務":{"BibtexOutTest":"to_bibtex の振る舞いを unittest で確かめる"},
#  "処理":["基本の出力を確かめる","著者の並びを確かめる","key の検査を確かめる","エスケープを確かめる","空の一覧を確かめる"]}
class BibtexOutTest(unittest.TestCase):
    # 基本の出力: 種類・key・項目が BibTeX の書式で並ぶことを確かめる
    def test_basic_output(self):
        # 1件の文献を組み立てる
        out = to_bibtex([{
            "key": "tomiya2026_a-1",
            "type": "article",
            "title": "Hello",
            "authors": ["Taro Yamada"],
            "year": 2026,
        }])
        # 期待する書式そのもので比べる
        expected = (
            "@article{tomiya2026_a-1,\n"
            "  author = {Taro Yamada},\n"
            "  title = {Hello},\n"
            "  year = {2026},\n"
            "}\n"
        )
        self.assertEqual(out, expected)

    # 著者の並び: 複数の著者は and で区切り、順序を保つことを確かめる
    def test_authors_joined_with_and_in_order(self):
        out = to_bibtex([{
            "key": "k1",
            "type": "book",
            "title": "T",
            "authors": ["A One", "B Two", "C Three"],
            "year": "2020",
        }])
        # 著者の行が and 区切りで、与えた順のまま出ることを確かめる
        self.assertIn("  author = {A One and B Two and C Three},\n", out)

    # key の検査: 英数字と _- 以外は ValueError になることを確かめる
    def test_invalid_key_rejected(self):
        # 空白・ドット・日本語・空文字はいずれも拒否する
        bad_keys = ["a b", "a.b", "鈴木", "", "a/b", "a}b"]
        for key in bad_keys:
            with self.subTest(key=key):
                with self.assertRaises(ValueError):
                    to_bibtex([{"key": key, "type": "article", "title": "T",
                                "authors": [], "year": 2020}])

    # key の検査: 英数字と _- だけの key は通ることを確かめる
    def test_valid_key_accepted(self):
        out = to_bibtex([{"key": "Abc_09-x", "type": "article", "title": "T",
                           "authors": [], "year": 2020}])
        self.assertTrue(out.startswith("@article{Abc_09-x,\n"))

    # 不正な type も ValueError で拒否することを確かめる
    def test_invalid_type_rejected(self):
        with self.assertRaises(ValueError):
            to_bibtex([{"key": "k", "type": "art{icle", "title": "T",
                        "authors": [], "year": 2020}])

    # エスケープ: 本文の波括弧と改行が BibTeX を壊さないことを確かめる
    def test_escape_braces_and_newlines(self):
        out = to_bibtex([{
            "key": "k",
            "type": "article",
            "title": "A {B} C\nD",
            "authors": ["X {Y}"],
            "year": 2021,
        }])
        # 波括弧は \{ \} になり、改行は空白になる
        self.assertIn("  title = {A \\{B\\} C D},\n", out)
        self.assertIn("  author = {X \\{Y\\}},\n", out)
        # エスケープ後は各項目が1行に収まる（改行が本文に残らない）
        for line in out.splitlines():
            self.assertNotIn("\r", line)

    # 著者が無い時は author の行を出さないことを確かめる
    def test_no_author_line_when_empty(self):
        out = to_bibtex([{"key": "k", "type": "misc", "title": "T",
                           "authors": [], "year": 2020}])
        self.assertNotIn("author", out)

    # 空の一覧: 何も出さず空文字列を返すことを確かめる
    def test_empty_list_returns_empty_string(self):
        self.assertEqual(to_bibtex([]), "")

    # 複数件: エントリが空行で区切られることを確かめる
    def test_multiple_entries_separated(self):
        out = to_bibtex([
            {"key": "a", "type": "article", "title": "T1", "authors": [], "year": 2001},
            {"key": "b", "type": "book", "title": "T2", "authors": [], "year": 2002},
        ])
        self.assertEqual(out.count("@"), 2)
        self.assertIn("}\n\n@book{b,", out)


if __name__ == "__main__":
    unittest.main()
