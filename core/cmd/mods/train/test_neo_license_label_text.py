import unittest

from neo_license_label_text import license_label_text


class TestLicenseLabelText(unittest.TestCase):
    # 正常系: 既知のライセンス名を表示名に変換する
    def test_mit(self):
        self.assertEqual(license_label_text("MIT"), "MIT ライセンス")

    def test_apache(self):
        self.assertEqual(license_label_text("Apache-2.0"), "Apache 2.0 ライセンス")

    def test_cc_by(self):
        self.assertEqual(license_label_text("CC-BY-4.0"), "CC BY 4.0")

    def test_custom(self):
        self.assertEqual(license_label_text("独自"), "独自ライセンス")

    def test_result_is_str(self):
        self.assertIsInstance(license_label_text("MIT"), str)

    def test_mit_label_contains_name(self):
        self.assertIn("MIT", license_label_text("MIT"))

    def test_repeat_call_same_result(self):
        self.assertEqual(license_label_text("MIT"), license_label_text("MIT"))

    def test_all_four_distinct(self):
        labels = {license_label_text(n) for n in ["MIT", "Apache-2.0", "CC-BY-4.0", "独自"]}
        self.assertEqual(len(labels), 4)

    # 異常系: 型違い・未知の名前
    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            license_label_text(None)

    def test_int_is_type_error(self):
        with self.assertRaises(TypeError):
            license_label_text(1)

    def test_bytes_is_type_error(self):
        with self.assertRaises(TypeError):
            license_label_text(b"MIT")

    def test_list_is_type_error(self):
        with self.assertRaises(TypeError):
            license_label_text(["MIT"])

    def test_unknown_is_value_error(self):
        with self.assertRaises(ValueError):
            license_label_text("GPL")

    def test_lowercase_is_value_error(self):
        with self.assertRaises(ValueError):
            license_label_text("mit")

    def test_empty_is_value_error(self):
        with self.assertRaises(ValueError):
            license_label_text("")

    def test_surrounding_space_is_value_error(self):
        with self.assertRaises(ValueError):
            license_label_text(" MIT ")


if __name__ == "__main__":
    unittest.main()
