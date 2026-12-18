import math
import unittest

from neo_dataset_dup_rate_text import neo_dataset_dup_rate_text


class NeoDatasetDupRateTextTest(unittest.TestCase):
    # 正常系: 百分率を小数 1 桁で表示する
    def test_format(self):
        self.assertEqual(neo_dataset_dup_rate_text(0.123), "重複 12.3%")
        self.assertEqual(neo_dataset_dup_rate_text(0.5), "重複 50.0%")

    # 境界と丸め: 0 と 1、四捨五入（.5 は切り上げ）
    def test_boundary_and_rounding(self):
        self.assertEqual(neo_dataset_dup_rate_text(0), "重複 0.0%")
        self.assertEqual(neo_dataset_dup_rate_text(1), "重複 100.0%")
        self.assertEqual(neo_dataset_dup_rate_text(0.12345), "重複 12.3%")
        self.assertEqual(neo_dataset_dup_rate_text(0.0125), "重複 1.3%")
        with self.assertRaises(ValueError):
            neo_dataset_dup_rate_text(1.5)
        with self.assertRaises(ValueError):
            neo_dataset_dup_rate_text(math.nan)

    # 型エラー: 数値以外と bool は TypeError
    def test_type_error(self):
        for bad in ("0.1", None, True):
            with self.assertRaises(TypeError):
                neo_dataset_dup_rate_text(bad)


if __name__ == "__main__":
    unittest.main()
