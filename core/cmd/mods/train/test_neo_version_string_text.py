import unittest

from neo_version_string_text import version_string


class VersionStringTest(unittest.TestCase):
    # 正常系: 「v主版.副版」の形と境界の 0 を確認する

    def test_joins_major_and_minor(self):
        self.assertEqual(version_string(1, 2), "v1.2")

    def test_zero_is_allowed_on_both_sides(self):
        self.assertEqual(version_string(0, 0), "v0.0")

    def test_zero_minor_is_shown(self):
        self.assertEqual(version_string(3, 0), "v3.0")

    def test_large_values_are_shown_as_is(self):
        self.assertEqual(version_string(10, 105), "v10.105")

    # 値エラー: 負の値は ValueError になることを確認する

    def test_negative_major_raises_value_error(self):
        with self.assertRaises(ValueError):
            version_string(-1, 0)

    def test_negative_minor_raises_value_error(self):
        with self.assertRaises(ValueError):
            version_string(0, -1)

    def test_boundary_just_below_zero_raises(self):
        # 境界の直前 -1 だけを狙い、0 は通ることと対で確認する
        with self.assertRaises(ValueError):
            version_string(0, -1)
        self.assertEqual(version_string(0, 0), "v0.0")

    # 型エラー: float・str・None・bool は TypeError になることを確認する

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            version_string(1.0, 2)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            version_string(True, 1)
        with self.assertRaises(TypeError):
            version_string(1, False)

    def test_none_and_str_raise_type_error(self):
        with self.assertRaises(TypeError):
            version_string(None, 1)
        with self.assertRaises(TypeError):
            version_string("1", 2)


if __name__ == "__main__":
    unittest.main()
