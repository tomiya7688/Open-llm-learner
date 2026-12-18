import unittest

from neo_tool_call_text import tool_call_text


class ToolCallTextTest(unittest.TestCase):
    # 正常系: 0 以上の回数が日本語の一行になることを確認する

    def test_zero_count(self):
        self.assertEqual(tool_call_text(0), "ツール呼び出し 0 回")

    def test_single_digit_count(self):
        self.assertEqual(tool_call_text(1), "ツール呼び出し 1 回")

    def test_two_digit_count(self):
        self.assertEqual(tool_call_text(12), "ツール呼び出し 12 回")

    def test_nine(self):
        self.assertEqual(tool_call_text(9), "ツール呼び出し 9 回")

    def test_ten(self):
        self.assertEqual(tool_call_text(10), "ツール呼び出し 10 回")

    def test_ninety_nine(self):
        self.assertEqual(tool_call_text(99), "ツール呼び出し 99 回")

    def test_hundred(self):
        self.assertEqual(tool_call_text(100), "ツール呼び出し 100 回")

    def test_large_count(self):
        self.assertEqual(tool_call_text(1234567), "ツール呼び出し 1234567 回")

    # 異常系: 負の値と型違い（bool を含む）を確認する

    def test_rejects_minus_one(self):
        with self.assertRaises(ValueError):
            tool_call_text(-1)

    def test_rejects_large_negative(self):
        with self.assertRaises(ValueError):
            tool_call_text(-100)

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            tool_call_text(1.0)

    def test_rejects_numeric_string(self):
        with self.assertRaises(TypeError):
            tool_call_text("3")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            tool_call_text(None)

    def test_rejects_true(self):
        with self.assertRaises(TypeError):
            tool_call_text(True)

    def test_rejects_false(self):
        with self.assertRaises(TypeError):
            tool_call_text(False)

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            tool_call_text([1])


if __name__ == "__main__":
    unittest.main()
