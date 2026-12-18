import unittest

from neo_file_size_text import neo_file_size_text


class NeoFileSizeTextTest(unittest.TestCase):
    # 正常系: 各単位の境界と小数 1 桁の表示を確認する

    def test_bytes_below_1kb(self):
        self.assertEqual(neo_file_size_text(0), "0 B")
        self.assertEqual(neo_file_size_text(1023), "1023 B")

    def test_kb_boundary_and_rounding(self):
        self.assertEqual(neo_file_size_text(1024), "1.0 KB")
        self.assertEqual(neo_file_size_text(1536), "1.5 KB")

    def test_mb_and_gb(self):
        self.assertEqual(neo_file_size_text(1024 ** 2), "1.0 MB")
        self.assertEqual(neo_file_size_text(5 * 1024 ** 3), "5.0 GB")

    def test_rounds_half_up_to_one_decimal(self):
        # 1024 × 1.25 = 1280 バイトは 1.25 KB → 小数 1 桁で切り上げ 1.3 KB
        self.assertEqual(neo_file_size_text(1280), "1.3 KB")

    # 拒否系: 負の値と型違いを確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_file_size_text(-1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_file_size_text(True)
        with self.assertRaises(TypeError):
            neo_file_size_text(1.5)
