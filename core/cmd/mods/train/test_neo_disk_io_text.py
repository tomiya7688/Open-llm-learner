import unittest

from neo_disk_io_text import disk_write_text


class DiskWriteTextTest(unittest.TestCase):
    # 正常系: 表示の形と小数 1 桁の書式を確認する

    def test_float_is_shown_with_one_decimal(self):
        self.assertEqual(disk_write_text(120.5), "書き込み 120.5 MB/s")

    def test_int_is_shown_with_one_decimal(self):
        self.assertEqual(disk_write_text(120), "書き込み 120.0 MB/s")

    def test_extra_decimals_are_cut_to_one_digit(self):
        self.assertEqual(disk_write_text(3.14159), "書き込み 3.1 MB/s")

    # 境界値: 0 は有効、負・NaN・無限大は ValueError にする

    def test_zero_is_valid(self):
        self.assertEqual(disk_write_text(0), "書き込み 0.0 MB/s")

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            disk_write_text(-0.1)

    def test_nan_and_infinity_raise_value_error(self):
        with self.assertRaises(ValueError):
            disk_write_text(float("nan"))
        with self.assertRaises(ValueError):
            disk_write_text(float("inf"))

    # 型エラー: bool・文字列・None は TypeError にする

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            disk_write_text(True)

    def test_string_and_none_raise_type_error(self):
        with self.assertRaises(TypeError):
            disk_write_text("120.5")
        with self.assertRaises(TypeError):
            disk_write_text(None)


if __name__ == "__main__":
    unittest.main()
