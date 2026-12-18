import unittest

from neo_tool_name_check import neo_tool_name_check


class NeoToolNameCheckTest(unittest.TestCase):
    # 正常系: 命名規則に合う名前を確認する

    def test_accepts_simple_lowercase_name(self):
        self.assertEqual(neo_tool_name_check("read"), {"ok": True, "problems": []})

    def test_accepts_name_with_digits_and_underscore(self):
        self.assertTrue(neo_tool_name_check("read_file_2")["ok"])

    def test_accepts_max_length_32(self):
        self.assertTrue(neo_tool_name_check("a" + "b" * 31)["ok"])

    def test_accepts_single_letter(self):
        self.assertTrue(neo_tool_name_check("x")["ok"])

    def test_accepts_name_ending_with_underscore(self):
        self.assertTrue(neo_tool_name_check("tool_")["ok"])

    def test_accepts_letter_then_digit(self):
        self.assertTrue(neo_tool_name_check("x9")["ok"])

    def test_accepts_digits_after_first_letter(self):
        self.assertTrue(neo_tool_name_check("a0123456789")["ok"])

    def test_ok_result_has_empty_problems(self):
        self.assertEqual(neo_tool_name_check("search")["problems"], [])

    # 異常系: 規則外の名前と型違いを確認する

    def test_rejects_uppercase(self):
        result = neo_tool_name_check("Tool")
        self.assertFalse(result["ok"])
        self.assertTrue(result["problems"])

    def test_rejects_leading_digit(self):
        self.assertFalse(neo_tool_name_check("1tool")["ok"])

    def test_rejects_leading_underscore(self):
        self.assertFalse(neo_tool_name_check("_tool")["ok"])

    def test_rejects_hyphen_and_space(self):
        self.assertFalse(neo_tool_name_check("tool-name")["ok"])
        self.assertFalse(neo_tool_name_check("tool name")["ok"])

    def test_rejects_length_33(self):
        self.assertFalse(neo_tool_name_check("a" + "b" * 32)["ok"])

    def test_rejects_empty_string(self):
        self.assertFalse(neo_tool_name_check("")["ok"])

    def test_rejects_trailing_newline(self):
        self.assertFalse(neo_tool_name_check("tool\n")["ok"])

    def test_rejects_non_ascii(self):
        self.assertFalse(neo_tool_name_check("ツール")["ok"])

    def test_raises_type_error_for_non_str(self):
        for value in (None, 123, b"tool", True):
            with self.assertRaises(TypeError):
                neo_tool_name_check(value)


if __name__ == "__main__":
    unittest.main()
