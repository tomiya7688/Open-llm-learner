import unittest

from neo_export_gb_text import export_gb_text

GIB = 1024 * 1024 * 1024


class ExportGbTextTest(unittest.TestCase):
    # 正常系: バイト数から GB 表示への換算と小数 1 桁の書式を確認する

    def test_zero_bytes(self):
        self.assertEqual(export_gb_text(0), "0.0 GB")

    def test_exactly_one_gib(self):
        self.assertEqual(export_gb_text(GIB), "1.0 GB")

    def test_one_and_a_half_gib(self):
        self.assertEqual(export_gb_text(GIB * 3 // 2), "1.5 GB")

    def test_two_and_a_half_gib(self):
        self.assertEqual(export_gb_text(GIB * 5 // 2), "2.5 GB")

    def test_ten_gib(self):
        self.assertEqual(export_gb_text(10 * GIB), "10.0 GB")

    def test_one_mib_rounds_to_zero_point_zero(self):
        self.assertEqual(export_gb_text(1024 * 1024), "0.0 GB")

    def test_just_below_one_gib(self):
        self.assertEqual(export_gb_text(GIB - 1), "1.0 GB")

    def test_large_value(self):
        self.assertEqual(export_gb_text(100 * GIB), "100.0 GB")


class ExportGbTextErrorTest(unittest.TestCase):
    # 異常系: 負の値は ValueError、型違いは TypeError になることを確認する

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            export_gb_text(-1)

    def test_large_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            export_gb_text(-GIB)

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            export_gb_text(1.0)

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            export_gb_text(None)

    def test_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            export_gb_text("1024")

    def test_bool_true_raises_type_error(self):
        with self.assertRaises(TypeError):
            export_gb_text(True)

    def test_bool_false_raises_type_error(self):
        with self.assertRaises(TypeError):
            export_gb_text(False)

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            export_gb_text([GIB])


if __name__ == "__main__":
    unittest.main()
