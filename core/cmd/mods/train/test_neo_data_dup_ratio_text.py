import unittest

from neo_data_dup_ratio_text import neo_data_dup_ratio_text


class NeoDataDupRatioTextTest(unittest.TestCase):
    # 正常系: 百分率を小数 1 桁で「重複 N.N%」にする
    def test_format(self):
        self.assertEqual(neo_data_dup_ratio_text(0.0), "重複 0.0%")
        self.assertEqual(neo_data_dup_ratio_text(0.25), "重複 25.0%")
        self.assertEqual(neo_data_dup_ratio_text(0.1234), "重複 12.3%")
        self.assertEqual(neo_data_dup_ratio_text(1.0), "重複 100.0%")

    # 型エラー: int・bool・文字列は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_dup_ratio_text(1)
        with self.assertRaises(TypeError):
            neo_data_dup_ratio_text(False)
        with self.assertRaises(TypeError):
            neo_data_dup_ratio_text("0.5")

    # 範囲外: 負・1.0 超過・NaN は ValueError
    def test_value_error(self):
        with self.assertRaises(ValueError):
            neo_data_dup_ratio_text(-0.01)
        with self.assertRaises(ValueError):
            neo_data_dup_ratio_text(1.01)
        with self.assertRaises(ValueError):
            neo_data_dup_ratio_text(float("nan"))


if __name__ == "__main__":
    unittest.main()
