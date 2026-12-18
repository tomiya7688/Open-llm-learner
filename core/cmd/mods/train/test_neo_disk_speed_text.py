import unittest

from neo_disk_speed_text import neo_disk_speed_text


class NeoDiskSpeedTextTest(unittest.TestCase):
    # 正常系: 表示形式と丸めを確認する

    def test_formats_one_decimal(self):
        self.assertEqual(neo_disk_speed_text(120.0), "120.0 MB/秒")

    def test_rounds_to_one_decimal(self):
        self.assertEqual(neo_disk_speed_text(12.36), "12.4 MB/秒")

    def test_accepts_int(self):
        self.assertEqual(neo_disk_speed_text(500), "500.0 MB/秒")

    def test_small_positive_value(self):
        self.assertEqual(neo_disk_speed_text(0.04), "0.0 MB/秒")

    def test_large_value(self):
        self.assertEqual(neo_disk_speed_text(3500.0), "3500.0 MB/秒")

    def test_integer_float_keeps_decimal(self):
        self.assertEqual(neo_disk_speed_text(7.0), "7.0 MB/秒")

    def test_returns_str(self):
        self.assertIsInstance(neo_disk_speed_text(1.0), str)

    def test_unit_suffix(self):
        self.assertTrue(neo_disk_speed_text(42.5).endswith("MB/秒"))

    # 異常系: 範囲外と型違いを確認する

    def test_rejects_zero(self):
        with self.assertRaises(ValueError):
            neo_disk_speed_text(0.0)

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_disk_speed_text(-1.0)

    def test_rejects_nan(self):
        with self.assertRaises(ValueError):
            neo_disk_speed_text(float("nan"))

    def test_rejects_inf(self):
        with self.assertRaises(ValueError):
            neo_disk_speed_text(float("inf"))

    def test_rejects_negative_inf(self):
        with self.assertRaises(ValueError):
            neo_disk_speed_text(float("-inf"))

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            neo_disk_speed_text(True)
        with self.assertRaises(TypeError):
            neo_disk_speed_text(False)

    def test_rejects_str(self):
        with self.assertRaises(TypeError):
            neo_disk_speed_text("100")

    def test_rejects_none_and_list(self):
        with self.assertRaises(TypeError):
            neo_disk_speed_text(None)
        with self.assertRaises(TypeError):
            neo_disk_speed_text([100.0])


if __name__ == "__main__":
    unittest.main()
