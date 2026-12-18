import unittest

from neo_license_check import neo_license_check


class NeoLicenseCheckTest(unittest.TestCase):
    # 正常系: 対応済みライセンスの判定を確認する

    def test_mit_is_ok(self):
        self.assertEqual(neo_license_check("MIT"), {"ok": True, "problems": []})

    def test_apache_is_ok(self):
        self.assertEqual(neo_license_check("Apache-2.0"), {"ok": True, "problems": []})

    def test_cc_by_is_ok(self):
        self.assertEqual(neo_license_check("CC-BY-4.0"), {"ok": True, "problems": []})

    def test_own_license_is_ok(self):
        self.assertEqual(neo_license_check("独自"), {"ok": True, "problems": []})

    def test_ok_result_has_empty_problems(self):
        self.assertEqual(neo_license_check("MIT")["problems"], [])

    def test_return_is_dict_with_ok_key(self):
        result = neo_license_check("MIT")
        self.assertIn("ok", result)
        self.assertIn("problems", result)

    def test_unsupported_license_is_not_ok(self):
        result = neo_license_check("GPL-3.0")
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["未対応のライセンス"])

    def test_empty_string_is_unsupported(self):
        result = neo_license_check("")
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["未対応のライセンス"])

    # 異常系: 表記揺れと型違いを確認する

    def test_lowercase_mit_is_unsupported(self):
        self.assertFalse(neo_license_check("mit")["ok"])

    def test_license_with_surrounding_space_is_unsupported(self):
        self.assertFalse(neo_license_check(" MIT ")["ok"])

    def test_similar_name_is_unsupported(self):
        self.assertFalse(neo_license_check("Apache-2")["ok"])

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_license_check(None)

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_license_check(1)

    def test_bytes_raise_type_error(self):
        with self.assertRaises(TypeError):
            neo_license_check(b"MIT")

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_license_check(["MIT"])

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_license_check(True)


if __name__ == "__main__":
    unittest.main()
