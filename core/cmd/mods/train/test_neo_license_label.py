import unittest

from neo_license_label import neo_license_label


class NeoLicenseLabelTest(unittest.TestCase):
    # 正常系: 各ライセンス ID の表示名を確認する

    def test_mit_label(self):
        self.assertEqual(neo_license_label("mit"), "MIT")

    def test_apache_label(self):
        self.assertEqual(neo_license_label("apache-2.0"), "Apache-2.0")

    def test_cc_by_label(self):
        self.assertEqual(neo_license_label("cc-by-4.0"), "CC BY 4.0")

    def test_proprietary_label(self):
        self.assertEqual(neo_license_label("proprietary"), "独自ライセンス")

    def test_returns_str(self):
        self.assertIsInstance(neo_license_label("mit"), str)

    def test_same_input_same_output(self):
        self.assertEqual(neo_license_label("mit"), neo_license_label("mit"))

    def test_labels_are_distinct(self):
        labels = {neo_license_label(k) for k in ("mit", "apache-2.0", "cc-by-4.0", "proprietary")}
        self.assertEqual(len(labels), 4)

    def test_lowercase_key_only(self):
        # 小文字の ID だけを表示名に変換する
        self.assertEqual(neo_license_label("mit"), "MIT")

    # 拒否系: 未知の ID と型違いを確認する

    def test_unknown_id_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_license_label("gpl-3.0")

    def test_empty_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_license_label("")

    def test_uppercase_id_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_license_label("MIT")

    def test_whitespace_id_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_license_label(" mit")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_license_label(None)

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_license_label(b"mit")

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_license_label(1)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_license_label(True)


if __name__ == "__main__":
    unittest.main()
