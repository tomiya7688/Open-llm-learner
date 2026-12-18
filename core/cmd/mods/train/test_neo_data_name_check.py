import unittest

from neo_data_name_check import neo_data_name_check


class NeoDataNameCheckTest(unittest.TestCase):
    # 正常系: 空白でなく 80 文字以下の名前は合格

    def test_simple_name_is_ok(self):
        self.assertEqual(neo_data_name_check("corpus"), {"ok": True, "problems": []})

    def test_eighty_chars_is_ok(self):
        self.assertTrue(neo_data_name_check("a" * 80)["ok"])

    def test_japanese_name_is_ok(self):
        self.assertTrue(neo_data_name_check("ニュース記事")["ok"])

    # 異常系: 空白だけ・空文字・81 文字以上は問題として返る

    def test_empty_is_not_ok(self):
        self.assertEqual(neo_data_name_check(""), {"ok": False, "problems": ["名前が空白だけ"]})

    def test_spaces_only_is_not_ok(self):
        self.assertEqual(neo_data_name_check("   "), {"ok": False, "problems": ["名前が空白だけ"]})

    def test_tab_only_is_not_ok(self):
        self.assertFalse(neo_data_name_check("\t\n")["ok"])

    def test_eighty_one_chars_is_not_ok(self):
        self.assertEqual(neo_data_name_check("a" * 81), {"ok": False, "problems": ["名前が 80 文字を超えている"]})

    def test_too_long_spaces_reports_both(self):
        result = neo_data_name_check(" " * 81)
        self.assertEqual(result["problems"], ["名前が空白だけ", "名前が 80 文字を超えている"])

    # 型違いは TypeError

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_name_check(None)

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_name_check(b"corpus")

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_name_check(True)


if __name__ == "__main__":
    unittest.main()
