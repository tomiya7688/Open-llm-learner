# doc_diff（U1905 文書の比較）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"DocDiffTest":"同一・追加のみ・削除のみ・空の文書・改行コードの違いを確かめる"},
#  "補足":["python3 -m unittest test_doc_diff -q で実行する"]}

import unittest

from doc_diff import diff_lines


# {"責務":{"DocDiffTest":"diff_lines の振る舞いを確かめる試験の集まり"}}
class DocDiffTest(unittest.TestCase):
    # {"責務":{"test_same_document":"全行が同じ文書は全行 same になる"}}
    def test_same_document(self):
        text = "a\nb\nc\n"
        self.assertEqual(
            diff_lines(text, text),
            [
                {"kind": "same", "text": "a"},
                {"kind": "same", "text": "b"},
                {"kind": "same", "text": "c"},
            ],
        )

    # {"責務":{"test_addition_only":"新文書に行を足しただけなら add だけが増える"}}
    def test_addition_only(self):
        result = diff_lines("a\nc\n", "a\nb\nc\n")
        self.assertEqual(
            result,
            [
                {"kind": "same", "text": "a"},
                {"kind": "add", "text": "b"},
                {"kind": "same", "text": "c"},
            ],
        )
        self.assertFalse(any(item["kind"] == "del" for item in result))

    # {"責務":{"test_deletion_only":"旧文書の行を消しただけなら del だけが増える"}}
    def test_deletion_only(self):
        result = diff_lines("a\nb\nc\n", "a\nc\n")
        self.assertEqual(
            result,
            [
                {"kind": "same", "text": "a"},
                {"kind": "del", "text": "b"},
                {"kind": "same", "text": "c"},
            ],
        )
        self.assertFalse(any(item["kind"] == "add" for item in result))

    # {"責務":{"test_replacement_puts_del_before_add":"置換は del の後に add が並ぶ"}}
    def test_replacement_puts_del_before_add(self):
        self.assertEqual(
            diff_lines("a\nx\nc\n", "a\ny\nc\n"),
            [
                {"kind": "same", "text": "a"},
                {"kind": "del", "text": "x"},
                {"kind": "add", "text": "y"},
                {"kind": "same", "text": "c"},
            ],
        )

    # {"責務":{"test_empty_documents":"空の文書は行を持たず、片方が空なら全行が add か del になる"}}
    def test_empty_documents(self):
        self.assertEqual(diff_lines("", ""), [])
        self.assertEqual(
            diff_lines("", "a\nb\n"),
            [{"kind": "add", "text": "a"}, {"kind": "add", "text": "b"}],
        )
        self.assertEqual(
            diff_lines("a\nb\n", ""),
            [{"kind": "del", "text": "a"}, {"kind": "del", "text": "b"}],
        )

    # {"責務":{"test_line_ending_difference_is_not_a_change":"CRLF と LF の違いだけなら全行 same になる"}}
    def test_line_ending_difference_is_not_a_change(self):
        result = diff_lines("a\r\nb\r\n", "a\nb\n")
        self.assertEqual(
            result,
            [{"kind": "same", "text": "a"}, {"kind": "same", "text": "b"}],
        )
        for item in result:
            self.assertNotIn("\r", item["text"])

    # {"責務":{"test_mixed_line_endings_and_no_trailing_newline":"混在した改行と末尾の改行なしを同じ行として扱う"}}
    def test_mixed_line_endings_and_no_trailing_newline(self):
        self.assertEqual(
            diff_lines("a\r\nb", "a\nb\nc\n"),
            [
                {"kind": "same", "text": "a"},
                {"kind": "same", "text": "b"},
                {"kind": "add", "text": "c"},
            ],
        )

    # {"責務":{"test_non_string_is_rejected":"文字列でない入力は TypeError になる"}}
    def test_non_string_is_rejected(self):
        with self.assertRaises(TypeError):
            diff_lines(None, "a\n")
        with self.assertRaises(TypeError):
            diff_lines("a\n", b"a\n")


if __name__ == "__main__":
    unittest.main()
