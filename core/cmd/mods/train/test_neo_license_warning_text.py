import unittest

from neo_license_warning_text import license_warning_text


class LicenseWarningTextTest(unittest.TestCase):
    # 正常系: proprietary と他の ID で注意文が切り替わることを確認する

    def test_proprietary_needs_permission(self):
        self.assertEqual(license_warning_text("proprietary"), "配布には許諾が必要")

    def test_mit_needs_check(self):
        self.assertEqual(license_warning_text("MIT"), "配布条件を確認")

    def test_apache_needs_check(self):
        self.assertEqual(license_warning_text("Apache-2.0"), "配布条件を確認")

    def test_gpl_needs_check(self):
        self.assertEqual(license_warning_text("GPL-3.0"), "配布条件を確認")

    def test_cc_license_needs_check(self):
        self.assertEqual(license_warning_text("cc-by-4.0"), "配布条件を確認")

    def test_capitalized_proprietary_needs_check(self):
        self.assertEqual(license_warning_text("Proprietary"), "配布条件を確認")

    def test_outer_spaces_of_proprietary_are_removed(self):
        self.assertEqual(license_warning_text("  proprietary  "), "配布には許諾が必要")

    def test_returns_str(self):
        self.assertIsInstance(license_warning_text("MIT"), str)

    # 拒否系: 空と型違いを確認する

    def test_empty_raises_value_error(self):
        with self.assertRaises(ValueError):
            license_warning_text("")

    def test_whitespace_raises_value_error(self):
        with self.assertRaises(ValueError):
            license_warning_text("   ")

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            license_warning_text(True)

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            license_warning_text(1)

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            license_warning_text(None)

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            license_warning_text(["MIT"])

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            license_warning_text(b"MIT")

    def test_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            license_warning_text({"id": "MIT"})


if __name__ == "__main__":
    unittest.main()
