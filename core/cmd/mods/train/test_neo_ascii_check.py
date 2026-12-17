import unittest

from neo_ascii_check import ascii_printable_check


class AsciiPrintableCheckTest(unittest.TestCase):
    # 正常系: 英数字・記号・空白だけの文字列が ok になることを確認する

    def test_printable_ascii_is_ok(self):
        self.assertEqual(ascii_printable_check("abc XYZ 019 !~"), {"ok": True, "problems": []})

    def test_empty_string_is_ok(self):
        self.assertTrue(ascii_printable_check("")["ok"])

    # 境界値: 0x20（空白）と 0x7E（~）は有効、その外側は問題にする

    def test_boundary_characters_are_ok(self):
        self.assertTrue(ascii_printable_check(" ~")["ok"])

    def test_control_character_below_0x20_is_a_problem(self):
        result = ascii_printable_check("a\x1fb")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_del_0x7f_is_a_problem(self):
        self.assertFalse(ascii_printable_check("a\x7f")["ok"])

    # 値エラー: タブ・改行・非 ASCII を問題にし、位置を報告することを確認する

    def test_tab_and_newline_are_problems(self):
        self.assertFalse(ascii_printable_check("a\tb")["ok"])
        self.assertFalse(ascii_printable_check("a\nb")["ok"])

    def test_non_ascii_reports_first_position(self):
        result = ascii_printable_check("ab あ")
        self.assertFalse(result["ok"])
        self.assertIn("位置 3", result["problems"][0])
        self.assertIn("U+3042", result["problems"][0])

    # 型エラー: str 以外を拒否することを確認する

    def test_rejects_non_str(self):
        for value in [None, b"abc", 123]:
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    ascii_printable_check(value)


if __name__ == "__main__":
    unittest.main()
