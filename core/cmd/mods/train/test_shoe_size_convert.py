# 靴のサイズ換算（U5209）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"shoe_size_convert の換算結果と拒否する入力を試験する"}}
import unittest

from shoe_size_convert import shoe_size_convert


class ShoeSizeConvertTest(unittest.TestCase):
    # {"責務":{"ShoeSizeConvertTest":"shoe_size_convert の換算結果と拒否する入力を試験する"}}

    # 試験名: 表の代表的な段（25.0 センチメートル）の換算
    def test_table_row_25cm(self):
        result = shoe_size_convert(25.0)
        self.assertEqual(result["日本"], 25.0)
        self.assertEqual(result["米国"], 7.0)
        self.assertEqual(result["欧州"], 40)

    # 試験名: 表の両端（22.0 と 28.0 センチメートル）の換算
    def test_table_edges(self):
        low = shoe_size_convert(22.0)
        high = shoe_size_convert(28.0)
        self.assertEqual((low["米国"], low["欧州"]), (4.0, 35))
        self.assertEqual((high["米国"], high["欧州"]), (10.0, 44))

    # 試験名: 0.5 刻みの段も表から換算できる
    def test_half_step_row(self):
        result = shoe_size_convert(24.5)
        self.assertEqual((result["日本"], result["米国"], result["欧州"]), (24.5, 6.5, 39))

    # 試験名: 表にない長さ、範囲外の長さは換算せず拒否する
    def test_rejects_length_not_in_table(self):
        with self.assertRaises(ValueError):
            shoe_size_convert(25.2)
        with self.assertRaises(ValueError):
            shoe_size_convert(21.5)
        with self.assertRaises(ValueError):
            shoe_size_convert(28.5)

    # 試験名: 数値でない値、真偽値、無限大・NaN は拒否する
    def test_rejects_non_numeric_values(self):
        with self.assertRaises(ValueError):
            shoe_size_convert("25")
        with self.assertRaises(ValueError):
            shoe_size_convert(True)
        with self.assertRaises(ValueError):
            shoe_size_convert(float("nan"))
        with self.assertRaises(ValueError):
            shoe_size_convert(float("inf"))

    # 試験名: 結果の単位（センチメートル）と表示の形を確かめる
    def test_result_unit_and_display(self):
        result = shoe_size_convert(25.0)
        self.assertEqual(result["単位"], "センチメートル")
        self.assertEqual(result["表示"], "日本 25.0 / 米国 7.0 / 欧州 40")


if __name__ == "__main__":
    unittest.main()
