# yeast_amount（U4719）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"パン種の量の計算結果と拒否する入力を試験する"}}
import unittest

from yeast_amount import yeast_grams


class YeastGramsTest(unittest.TestCase):
    # {"責務":{"YeastGramsTest":"yeast_grams の計算結果と拒否する入力を試験する"}}

    # 試験名: 小麦粉の重さと発酵の時間から、パン種の量を割合で返す
    def test_amount_follows_ratio_and_time(self):
        # 基準の 60 分では小麦粉の 1 パーセント（500 グラムなら 5.0 グラム）
        self.assertEqual(yeast_grams(500, 60), 5.0)
        # 発酵が 2 倍なら量は半分
        self.assertEqual(yeast_grams(500, 120), 2.5)
        # 発酵が半分なら量は 2 倍
        self.assertEqual(yeast_grams(500, 30), 10.0)

    # 発酵の時間が範囲外、または数値でない時は拒否する
    def test_rejects_time_out_of_range(self):
        with self.assertRaises(ValueError):
            yeast_grams(500, 29)
        with self.assertRaises(ValueError):
            yeast_grams(500, 241)
        with self.assertRaises(ValueError):
            yeast_grams(500, "60")
        with self.assertRaises(ValueError):
            yeast_grams(500, float("nan"))

    # 小麦粉の重さが 0 以下、または数値でない時は拒否する
    def test_rejects_invalid_flour(self):
        with self.assertRaises(ValueError):
            yeast_grams(0, 60)
        with self.assertRaises(ValueError):
            yeast_grams(-100, 60)
        with self.assertRaises(ValueError):
            yeast_grams(True, 60)


if __name__ == "__main__":
    unittest.main()
