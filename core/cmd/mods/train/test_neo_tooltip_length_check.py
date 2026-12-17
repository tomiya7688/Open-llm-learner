import unittest

from neo_tooltip_length_check import neo_tooltip_length_check


class TooltipLengthCheckTest(unittest.TestCase):
    # 正常系: 1 文字以上 120 文字以下は ok になることを確認する

    def test_one_char_is_ok(self):
        self.assertEqual(neo_tooltip_length_check("量"), {"ok": True, "problems": []})

    def test_120_chars_is_ok(self):
        self.assertTrue(neo_tooltip_length_check("あ" * 120)["ok"])

    def test_typical_sentence_is_ok(self):
        self.assertTrue(neo_tooltip_length_check("学習率を入力します")["ok"])

    def test_119_chars_is_ok(self):
        self.assertTrue(neo_tooltip_length_check("x" * 119)["ok"])

    def test_ascii_one_char_is_ok(self):
        self.assertTrue(neo_tooltip_length_check("x")["ok"])

    def test_problems_empty_when_ok(self):
        self.assertEqual(neo_tooltip_length_check("説明")["problems"], [])

    def test_multiline_within_limit_is_ok(self):
        self.assertTrue(neo_tooltip_length_check("一行目\n二行目")["ok"])

    def test_spaces_only_within_limit_is_ok(self):
        self.assertTrue(neo_tooltip_length_check("  ")["ok"])

    # 異常系: 空・長すぎ・型違いを確認する

    def test_empty_is_not_ok(self):
        self.assertEqual(
            neo_tooltip_length_check(""),
            {"ok": False, "problems": ["ツールチップの長さが範囲外"]},
        )

    def test_121_chars_is_not_ok(self):
        self.assertFalse(neo_tooltip_length_check("あ" * 121)["ok"])

    def test_long_ascii_is_not_ok(self):
        self.assertFalse(neo_tooltip_length_check("x" * 500)["ok"])

    def test_200_chars_is_not_ok(self):
        self.assertFalse(neo_tooltip_length_check("y" * 200)["ok"])

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_tooltip_length_check(10)

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_tooltip_length_check(None)

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_tooltip_length_check(["説明"])

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_tooltip_length_check(b"tip")


if __name__ == "__main__":
    unittest.main()
