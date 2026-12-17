import unittest

from neo_file_size_mb_text import file_size_mb_text


class FileSizeMbTextTest(unittest.TestCase):
    # 正常系: 1024 進の換算と小数第1位の表示を確認する

    def test_zero_bytes(self):
        self.assertEqual(file_size_mb_text(0), "0.0 MB")

    def test_one_mebibyte(self):
        self.assertEqual(file_size_mb_text(1024 * 1024), "1.0 MB")

    def test_three_and_half_mb(self):
        self.assertEqual(file_size_mb_text(int(3.5 * 1024 * 1024)), "3.5 MB")

    def test_under_one_mb_shows_decimal(self):
        self.assertEqual(file_size_mb_text(512 * 1024), "0.5 MB")

    def test_one_byte_is_tiny(self):
        self.assertEqual(file_size_mb_text(1), "0.0 MB")

    def test_large_value(self):
        self.assertEqual(file_size_mb_text(1024 * 1024 * 2048), "2048.0 MB")

    def test_one_gib_shows_mb(self):
        self.assertEqual(file_size_mb_text(1024 ** 3), "1024.0 MB")

    def test_just_below_one_mb(self):
        self.assertEqual(file_size_mb_text(1024 * 1024 - 1), "1.0 MB")

    # 拒否系: 負の値と型違いを確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            file_size_mb_text(-1)

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            file_size_mb_text(True)

    def test_rejects_float_and_str(self):
        with self.assertRaises(TypeError):
            file_size_mb_text(1.5)
        with self.assertRaises(TypeError):
            file_size_mb_text("100")


    def test_two_mb(self):
        self.assertEqual(file_size_mb_text(2 * 1024 * 1024), "2.0 MB")

    def test_ten_mb(self):
        self.assertEqual(file_size_mb_text(10 * 1024 * 1024), "10.0 MB")

    def test_quarter_mb(self):
        self.assertEqual(file_size_mb_text(300 * 1024), "0.3 MB")

    def test_one_and_three_tenths_mb(self):
        self.assertEqual(file_size_mb_text(1024 * 1024 + 300 * 1024), "1.3 MB")

    def test_kilobyte_is_point_zero(self):
        self.assertEqual(file_size_mb_text(1024), "0.0 MB")

    def test_rejects_large_negative(self):
        with self.assertRaises(ValueError):
            file_size_mb_text(-1024 * 1024)

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            file_size_mb_text(None)

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            file_size_mb_text([1024])

    def test_rejects_nan_float(self):
        with self.assertRaises(TypeError):
            file_size_mb_text(float("nan"))

    def test_rejects_negative_float(self):
        with self.assertRaises(TypeError):
            file_size_mb_text(-1.0)


if __name__ == "__main__":
    unittest.main()
