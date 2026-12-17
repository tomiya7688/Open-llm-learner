import unittest

from neo_license_id_check import ALLOWED_LICENSE_IDS, check_license_id


class CheckLicenseIdTest(unittest.TestCase):
    # 正常系: 対応する 3 つの ID が通ることを確認する

    def test_each_allowed_id_is_ok(self):
        for license_id in ("MIT", "Apache-2.0", "CC-BY-4.0"):
            with self.subTest(license_id=license_id):
                result = check_license_id(license_id)
                self.assertTrue(result["ok"])
                self.assertEqual(result["problems"], [])

    def test_allowed_list_matches_spec(self):
        self.assertEqual(ALLOWED_LICENSE_IDS, ("MIT", "Apache-2.0", "CC-BY-4.0"))

    # 境界・値エラー: 空、表記揺れ、空白付き、近い別名を問題にすることを確認する

    def test_empty_string_is_reported(self):
        result = check_license_id("")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_lowercase_mit_is_reported(self):
        # 表記の揺れは別の ID として扱う
        result = check_license_id("mit")
        self.assertFalse(result["ok"])

    def test_surrounding_space_is_reported(self):
        result = check_license_id("MIT ")
        self.assertFalse(result["ok"])

    def test_unknown_id_is_reported_with_choices(self):
        result = check_license_id("GPL-3.0")
        self.assertFalse(result["ok"])
        # 問題文に対応 ID の一覧が含まれることを確認する
        self.assertIn("MIT, Apache-2.0, CC-BY-4.0", result["problems"][0])

    def test_similar_name_is_reported(self):
        # Apache-2.0 の省略形は対応外として扱う
        result = check_license_id("Apache2.0")
        self.assertFalse(result["ok"])

    # 型エラー: str 以外を拒否することを確認する

    def test_non_str_is_type_error(self):
        for value in (None, b"MIT", 0, ["MIT"]):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    check_license_id(value)


if __name__ == "__main__":
    unittest.main()
