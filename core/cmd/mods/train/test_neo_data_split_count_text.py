import unittest

from neo_data_split_count_text import neo_data_split_count_text


class NeoDataSplitCountTextTest(unittest.TestCase):
    # 正常系: 総数と割合から件数を求め、四捨五入した int を返す
    def test_normal(self):
        self.assertEqual(neo_data_split_count_text(100, 0.2), 20)
        self.assertEqual(neo_data_split_count_text(10, 0.25), 3)
        self.assertIsInstance(neo_data_split_count_text(10, 0.25), int)

    # 境界: 割合 0 と 1、総数 0、四捨五入の境界（0.5 は切り上げ）
    def test_boundary(self):
        self.assertEqual(neo_data_split_count_text(50, 0.0), 0)
        self.assertEqual(neo_data_split_count_text(50, 1.0), 50)
        self.assertEqual(neo_data_split_count_text(0, 0.7), 0)
        self.assertEqual(neo_data_split_count_text(1, 0.5), 1)

    # 型エラー: bool・float の総数、int の割合は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_split_count_text(True, 0.5)
        with self.assertRaises(TypeError):
            neo_data_split_count_text(10.0, 0.5)
        with self.assertRaises(TypeError):
            neo_data_split_count_text(10, "0.5")

    # 範囲外: 総数が負、割合が 0〜1 の外や NaN は ValueError
    def test_value_error(self):
        with self.assertRaises(ValueError):
            neo_data_split_count_text(-1, 0.5)
        with self.assertRaises(ValueError):
            neo_data_split_count_text(10, 1.5)
        with self.assertRaises(ValueError):
            neo_data_split_count_text(10, float("nan"))


if __name__ == "__main__":
    unittest.main()
