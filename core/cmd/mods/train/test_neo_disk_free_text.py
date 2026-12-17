import unittest

from neo_disk_free_text import disk_free_text


class DiskFreeTextTest(unittest.TestCase):
    # 正常系: GB と MB の表示を確認する

    def test_shows_gb_with_one_decimal(self):
        self.assertEqual(disk_free_text(12.5), "空き 12.5 GB")
        self.assertEqual(disk_free_text(3), "空き 3.0 GB")

    def test_shows_mb_below_one_gb(self):
        self.assertEqual(disk_free_text(0.5), "空き 512 MB")
        self.assertEqual(disk_free_text(0), "空き 0 MB")

    # 境界値: 1 GB の前後と四捨五入を確認する

    def test_boundary_at_one_gb(self):
        self.assertEqual(disk_free_text(1.0), "空き 1.0 GB")
        self.assertEqual(disk_free_text(0.999), "空き 1023 MB")

    def test_rounds_half_up_to_one_decimal(self):
        self.assertEqual(disk_free_text(12.25), "空き 12.3 GB")
        self.assertEqual(disk_free_text(12.24), "空き 12.2 GB")

    # 拒否系: 型違いと範囲外を確認する

    def test_rejects_bool_and_non_numbers(self):
        with self.assertRaises(TypeError):
            disk_free_text(True)
        with self.assertRaises(TypeError):
            disk_free_text("1")
        with self.assertRaises(TypeError):
            disk_free_text(None)

    def test_rejects_negative_or_nonfinite(self):
        with self.assertRaises(ValueError):
            disk_free_text(-0.1)
        with self.assertRaises(ValueError):
            disk_free_text(float("nan"))
        with self.assertRaises(ValueError):
            disk_free_text(float("inf"))


if __name__ == "__main__":
    unittest.main()
