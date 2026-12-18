import math
import unittest

from neo_dataset_token_mean_text import neo_dataset_token_mean_text


class NeoDatasetTokenMeanTextTest(unittest.TestCase):
    # 正常系: 平均トークン数を小数 1 桁で表示する
    def test_format(self):
        self.assertEqual(neo_dataset_token_mean_text(12.34), "平均 12.3 トークン")
        self.assertEqual(neo_dataset_token_mean_text(7), "平均 7.0 トークン")

    # 境界と丸め: 0 は受け付け、負は ValueError、.5 は切り上げ
    def test_boundary_and_rounding(self):
        self.assertEqual(neo_dataset_token_mean_text(0), "平均 0.0 トークン")
        self.assertEqual(neo_dataset_token_mean_text(0.25), "平均 0.3 トークン")
        with self.assertRaises(ValueError):
            neo_dataset_token_mean_text(-0.1)
        for bad in (math.nan, math.inf):
            with self.assertRaises(ValueError):
                neo_dataset_token_mean_text(bad)

    # 型エラー: 数値以外と bool は TypeError
    def test_type_error(self):
        for bad in ("12", None, True):
            with self.assertRaises(TypeError):
                neo_dataset_token_mean_text(bad)


if __name__ == "__main__":
    unittest.main()
