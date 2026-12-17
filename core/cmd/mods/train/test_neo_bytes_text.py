import unittest

from neo_bytes_text import bytes_text


class BytesTextTest(unittest.TestCase):
    # 正常系: バイトと各単位の表示を確認する

    def test_bytes_below_one_kilobyte(self):
        self.assertEqual(bytes_text(512), "512 B")

    def test_kilobytes_with_one_decimal(self):
        self.assertEqual(bytes_text(1536), "1.5 KB")

    def test_keeps_trailing_zero(self):
        self.assertEqual(bytes_text(2 * 1024 ** 3), "2.0 GB")

    # 境界値: 単位の切り替わりと 0 の扱いを確認する

    def test_zero_and_unit_boundaries(self):
        self.assertEqual(bytes_text(0), "0 B")
        self.assertEqual(bytes_text(1023), "1023 B")
        self.assertEqual(bytes_text(1024), "1.0 KB")

    def test_rounding_carries_to_next_unit(self):
        # 1023.96 KB は小数第1位で 1024.0 になるため、MB に繰り上げる
        self.assertEqual(bytes_text(1048575), "1.0 MB")

    def test_round_half_up_on_tenths(self):
        # 1024 * 1.25 は 1.25 KB なので、小数第1位は切り上げて 1.3 KB
        self.assertEqual(bytes_text(1280), "1.3 KB")

    # 拒否系: 負数、float、bool を確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            bytes_text(-1)

    def test_rejects_float_and_bool(self):
        with self.assertRaises(TypeError):
            bytes_text(1.5)
        with self.assertRaises(TypeError):
            bytes_text(True)


if __name__ == "__main__":
    unittest.main()
