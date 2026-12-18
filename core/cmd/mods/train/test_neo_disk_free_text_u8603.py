import unittest

from neo_disk_free_text_u8603 import neo_disk_free_text_u8603


class NeoDiskFreeTextU8603Test(unittest.TestCase):
    # 正常系: 小数 1 桁の表示と四捨五入を確認する

    def test_shows_one_decimal(self):
        self.assertEqual(neo_disk_free_text_u8603(120), "空き容量 120.0 GB")
        self.assertEqual(neo_disk_free_text_u8603(0), "空き容量 0.0 GB")

    def test_rounds_half_up_to_one_decimal(self):
        self.assertEqual(neo_disk_free_text_u8603(50.25), "空き容量 50.3 GB")
        self.assertEqual(neo_disk_free_text_u8603(50.2), "空き容量 50.2 GB")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative_or_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_disk_free_text_u8603(-5.0)
        with self.assertRaises(ValueError):
            neo_disk_free_text_u8603(float("-inf"))

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_disk_free_text_u8603(True)
        with self.assertRaises(TypeError):
            neo_disk_free_text_u8603("100")


if __name__ == "__main__":
    unittest.main()
