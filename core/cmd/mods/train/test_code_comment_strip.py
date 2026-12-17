# code_comment_strip の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"言語ごとのコメント除去、引用符の中の無視、不正な入力の拒否を試験する"}}
import unittest

from code_comment_strip import code_comment_strip


class CodeCommentStripTest(unittest.TestCase):
    # {"責務":{"CodeCommentStripTest":"code_comment_strip の正常・壊れた・空の入力を試験する"}}

    # 正常な例: Python の # コメントを除き、除いた行数を数える
    def test_python_comment_removed(self):
        result = code_comment_strip("x = 1  # 値\ny = 2", "python")
        self.assertEqual(result, {"text": "x = 1\ny = 2", "removed": 1})

    # 正常な例: JavaScript と C の // コメントを除く
    def test_slash_comment_for_javascript_and_c(self):
        for language in ("javascript", "c"):
            result = code_comment_strip("int a; // note", language)
            self.assertEqual(result, {"text": "int a;", "removed": 1})

    # 正常な例: 引用符の中のコメント記号は残す
    def test_marker_inside_string_is_kept(self):
        result = code_comment_strip('s = "a # b"', "python")
        self.assertEqual(result, {"text": 's = "a # b"', "removed": 0})

    # 壊れた例: 未対応の言語名は ValueError
    def test_unsupported_language_raises_value_error(self):
        with self.assertRaises(ValueError):
            code_comment_strip("x", "ruby")

    # 壊れた例: 文字列でない入力は TypeError
    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            code_comment_strip("x", None)
        with self.assertRaises(TypeError):
            code_comment_strip(None, "python")

    # 空の入力: 空の文字列は ValueError
    def test_empty_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            code_comment_strip("", "python")


if __name__ == "__main__":
    unittest.main()
