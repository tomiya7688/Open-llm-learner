# bar_seconds（U5523）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"速さと拍の数から一小節の時間を求める関数の計算結果、拒否する入力、結果の型と表示を試験する"}}
import unittest

from bar_seconds import bar_seconds


class BarSecondsTest(unittest.TestCase):
    # {"責務":{"BarSecondsTest":"bar_seconds の計算結果、拒否する入力、結果の型と表示を試験する"}}

    # 試験名: 代表的な値で 拍の数 × 60 ÷ 速さを小数第二位に四捨五入した値になる
    def test_representative_values(self):
        # 120 拍毎分の 4 拍は 2.00 秒
        self.assertEqual(bar_seconds(120, 4)["値"], 2.0)
        # 90 拍毎分の 3 拍は 2.00 秒
        self.assertEqual(bar_seconds(90, 3)["値"], 2.0)
        # 100 拍毎分の 3 拍は 1.8 秒
        self.assertEqual(bar_seconds(100, 3)["値"], 1.8)
        # 77 拍毎分の 4 拍は 3.1168… なので 3.12 秒
        self.assertEqual(bar_seconds(77, 4)["値"], 3.12)
        # 96 拍毎分の 3 拍は 1.875 なので四捨五入で 1.88 秒
        self.assertEqual(bar_seconds(96, 3)["値"], 1.88)

    # 試験名: 負の値や範囲外の入力は ValueError にする
    def test_rejects_negative_and_out_of_range(self):
        with self.assertRaises(ValueError):
            bar_seconds(-120, 4)
        with self.assertRaises(ValueError):
            bar_seconds(29, 4)
        with self.assertRaises(ValueError):
            bar_seconds(241, 4)
        with self.assertRaises(ValueError):
            bar_seconds(120, 1)
        with self.assertRaises(ValueError):
            bar_seconds(120, 13)
        # 拍の数は整数だけ受け付ける（小数を拒否する）
        with self.assertRaises(ValueError):
            bar_seconds(120, 4.5)
        # 数値でない入力（文字列と bool）も拒否する
        with self.assertRaises(ValueError):
            bar_seconds("120", 4)
        with self.assertRaises(ValueError):
            bar_seconds(120, True)

    # 試験名: 結果の単位と表示の形を確かめる
    def test_unit_and_display(self):
        result = bar_seconds(120, 4)
        # 結果は辞書で、値は float、単位は秒
        self.assertIsInstance(result, dict)
        self.assertIsInstance(result["値"], float)
        self.assertEqual(result["単位"], "秒")
        # 表示は小数第二位まで書いた秒表記
        self.assertEqual(result["表示"], "2.00 秒")


if __name__ == "__main__":
    unittest.main()
