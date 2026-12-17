# bracket_balance_check の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"括弧の対応、引用符の中の無視、不一致の位置と判定名を試験する"}}
import unittest

from bracket_balance_check import bracket_balance_check


class BracketBalanceCheckTest(unittest.TestCase):
    # {"責務":{"BracketBalanceCheckTest":"bracket_balance_check の正常・壊れた・空の入力を試験する"}}

    # 正常な例: 入れ子の括弧が対応し、判定名は「一致」で位置は None
    def test_nested_brackets_match(self):
        result = bracket_balance_check("f(a[1], {b: (2)})")
        self.assertEqual(result["判定"], "一致")
        self.assertIsNone(result["位置"])
        self.assertIsNone(result["文字"])

    # 正常な例: 引用符の中の括弧は数えない
    def test_brackets_inside_quotes_are_ignored(self):
        result = bracket_balance_check('{"a": "))(("}')
        self.assertEqual(result["判定"], "一致")

    # 正常な例: 閉じていない引用符（don't）は普通の文字として扱い、後ろの括弧を数える
    def test_unclosed_apostrophe_is_plain_text(self):
        result = bracket_balance_check("don't (x)")
        self.assertEqual(result["判定"], "一致")

    # 壊れた例: 閉じ忘れは、最初に開いたままの括弧の位置で不一致
    def test_unclosed_opener_reports_its_position(self):
        result = bracket_balance_check("a(b[c]")
        self.assertEqual(result["判定"], "不一致")
        self.assertEqual(result["位置"], 1)
        self.assertEqual(result["文字"], "(")

    # 壊れた例: 種類の違う閉じ括弧は、その位置で不一致
    def test_mismatched_closer_reports_its_position(self):
        result = bracket_balance_check("(]")
        self.assertEqual(result["判定"], "不一致")
        self.assertEqual(result["位置"], 1)
        self.assertEqual(result["文字"], "]")

    # 壊れた例: 開き括弧の無い閉じ括弧は、その位置で不一致
    def test_extra_closer_reports_its_position(self):
        result = bracket_balance_check("ab)")
        self.assertEqual(result["判定"], "不一致")
        self.assertEqual(result["位置"], 2)

    # 空の入力: 括弧が無いので一致とし、位置は None
    def test_empty_input_is_match(self):
        result = bracket_balance_check("")
        self.assertEqual(result, {"判定": "一致", "位置": None, "文字": None, "理由": "括弧は対応している"})

    # 不正な型は ValueError
    def test_non_string_raises(self):
        with self.assertRaises(ValueError):
            bracket_balance_check(None)


if __name__ == "__main__":
    unittest.main()
