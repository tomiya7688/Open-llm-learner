import unittest

from neo_disk_free_text_u8962 import disk_free_text_u8962


class DiskFreeTextU8962Test(unittest.TestCase):
    # 正常系: 1024 進の GB 換算と小数 1 桁の表示を確認する

    def test_shows_gb_with_one_decimal(self):
        self.assertEqual(disk_free_text_u8962(1024 ** 3), "1.0 GB")
        self.assertEqual(disk_free_text_u8962(5 * 1024 ** 3), "5.0 GB")

    def test_truncates_instead_of_rounding(self):
        # 1.99 GB は四捨五入せず 1.9 GB にする
        self.assertEqual(disk_free_text_u8962(int(1.99 * 1024 ** 3)), "1.9 GB")
        self.assertEqual(disk_free_text_u8962(1536 * 1024 ** 2), "1.5 GB")

    # 範囲境界: 0 と 1 バイト未満の表示を確認する

    def test_boundary_zero_and_small(self):
        self.assertEqual(disk_free_text_u8962(0), "0.0 GB")
        self.assertEqual(disk_free_text_u8962(1), "0.0 GB")

    def test_boundary_just_below_next_tenth(self):
        # 0.1 GB（約 107374182.4 バイト）の直前は切り捨てで 0.0 GB のまま
        self.assertEqual(disk_free_text_u8962(107374182), "0.0 GB")
        self.assertEqual(disk_free_text_u8962(107374183), "0.1 GB")

    # 拒否系: 型違い（bool を含む）と負の値を確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            disk_free_text_u8962(True)
        with self.assertRaises(TypeError):
            disk_free_text_u8962(1.0)
        with self.assertRaises(TypeError):
            disk_free_text_u8962("1")

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            disk_free_text_u8962(-1)


if __name__ == "__main__":
    unittest.main()
