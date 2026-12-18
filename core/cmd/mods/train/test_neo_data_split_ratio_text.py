import unittest

from neo_data_split_ratio_text import neo_data_split_ratio_text


class NeoDataSplitRatioTextTest(unittest.TestCase):
    # 正常系: 学習の割合を百分率にして、残りを検証の割合にする
    def test_text(self):
        self.assertEqual(neo_data_split_ratio_text(0.8), "学習 80% / 検証 20%")
        self.assertEqual(neo_data_split_ratio_text(0.5), "学習 50% / 検証 50%")
        self.assertEqual(neo_data_split_ratio_text(0.85), "学習 85% / 検証 15%")

    # 境界: 表示で 0% が出ないよう 1 以上 99 以下に収める
    def test_boundary_display(self):
        self.assertEqual(neo_data_split_ratio_text(0.001), "学習 1% / 検証 99%")
        self.assertEqual(neo_data_split_ratio_text(0.999), "学習 99% / 検証 1%")

    # 範囲外: 0.0・1.0・負の値・NaN は ValueError
    def test_out_of_range(self):
        for bad in [0.0, 1.0, -0.5, 2.0, float("nan")]:
            with self.assertRaises(ValueError):
                neo_data_split_ratio_text(bad)

    # 型エラー: int・bool・str は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_split_ratio_text(1)
        with self.assertRaises(TypeError):
            neo_data_split_ratio_text(False)
        with self.assertRaises(TypeError):
            neo_data_split_ratio_text("0.8")


if __name__ == "__main__":
    unittest.main()
