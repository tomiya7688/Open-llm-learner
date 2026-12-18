import unittest

from neo_json_key_check_u8529 import json_key_check_u8529


class JsonKeyCheckU8529Test(unittest.TestCase):
    # 正常系: 許可された形式のキー名が ok になることを確認する

    def test_simple_lowercase(self):
        self.assertEqual(json_key_check_u8529("name"), {"ok": True, "problems": []})

    def test_uppercase(self):
        self.assertEqual(json_key_check_u8529("NAME"), {"ok": True, "problems": []})

    def test_leading_underscore(self):
        self.assertEqual(json_key_check_u8529("_private"), {"ok": True, "problems": []})

    def test_only_underscore(self):
        self.assertEqual(json_key_check_u8529("_"), {"ok": True, "problems": []})

    def test_digits_after_first_char(self):
        self.assertEqual(json_key_check_u8529("item2_x"), {"ok": True, "problems": []})

    def test_mixed_case_and_underscore(self):
        self.assertEqual(json_key_check_u8529("Max_Size_1"), {"ok": True, "problems": []})

    def test_single_letter(self):
        self.assertEqual(json_key_check_u8529("a"), {"ok": True, "problems": []})

    def test_long_key(self):
        key = "a" * 100
        self.assertEqual(json_key_check_u8529(key), {"ok": True, "problems": []})


class JsonKeyCheckU8529ErrorTest(unittest.TestCase):
    # 異常系: 形式違いは ok が False になり、型違いは TypeError になることを確認する

    def test_empty_string_is_not_ok(self):
        result = json_key_check_u8529("")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_leading_digit_is_not_ok(self):
        self.assertFalse(json_key_check_u8529("1abc")["ok"])

    def test_hyphen_is_not_ok(self):
        self.assertFalse(json_key_check_u8529("my-key")["ok"])

    def test_space_is_not_ok(self):
        self.assertFalse(json_key_check_u8529("my key")["ok"])

    def test_trailing_newline_is_not_ok(self):
        self.assertFalse(json_key_check_u8529("abc\n")["ok"])

    def test_non_ascii_is_not_ok(self):
        self.assertFalse(json_key_check_u8529("名前")["ok"])

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            json_key_check_u8529(None)

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            json_key_check_u8529(10)


if __name__ == "__main__":
    unittest.main()
