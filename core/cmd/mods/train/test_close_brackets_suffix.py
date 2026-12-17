# close_brackets_suffix の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"足りない閉じ括弧の算出を、正常・壊れた・空の入力で試験する"}}
import unittest

from close_brackets_suffix import close_brackets_suffix


class CloseBracketsSuffixTest(unittest.TestCase):
    # {"責務":{"CloseBracketsSuffixTest":"close_brackets_suffix の補完・不一致・拒否する入力を試験する"}}

    # 試験名: 開いた括弧が残っていれば、逆順の閉じ括弧を返す
    def test_open_brackets_return_reversed_closers(self):
        result = close_brackets_suffix('{"a": [1, (2')
        self.assertIsInstance(result, dict)
        self.assertEqual(result["判定"], "open")
        self.assertEqual(result["足りない閉じ括弧"], ")]}")
        self.assertIsNone(result["不一致の位置"])
        self.assertEqual(result["文言"], "足りない閉じ記号があります")

    # 試験名: 文字列の中の括弧は数えない
    def test_brackets_inside_string_are_ignored(self):
        result = close_brackets_suffix('{"a": "(]"')
        self.assertEqual(result["判定"], "open")
        self.assertEqual(result["足りない閉じ括弧"], "}")

    # 試験名: 文字列が閉じていなければ、閉じ引用符を先に付ける
    def test_unterminated_string_adds_quote_first(self):
        result = close_brackets_suffix('["abc')
        self.assertEqual(result["足りない閉じ括弧"], '"]')

    # 試験名: 対応の壊れた閉じ括弧は mismatch になり、位置を返す
    def test_mismatched_closer_is_reported(self):
        result = close_brackets_suffix("{]")
        self.assertEqual(result["判定"], "mismatch")
        self.assertEqual(result["足りない閉じ括弧"], "")
        self.assertEqual(result["不一致の位置"], 1)
        self.assertEqual(result["文言"], "閉じ括弧の対応が壊れています")

    # 試験名: 空の文字列と、全て閉じた文字列は complete になる
    def test_empty_and_closed_inputs_are_complete(self):
        self.assertEqual(close_brackets_suffix("")["判定"], "complete")
        result = close_brackets_suffix("[()]")
        self.assertEqual(result["判定"], "complete")
        self.assertEqual(result["足りない閉じ括弧"], "")
        self.assertEqual(result["文言"], "閉じ記号は足りています")

    # 試験名: 文字列以外は ValueError になる
    def test_non_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            close_brackets_suffix(["("])


if __name__ == "__main__":
    unittest.main()
