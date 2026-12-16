# kerosene_days の試験（U4517）。残りの量を使用量で割って切り捨てる計算と、不正入力の ValueError を確かめる。
# {"責務":{"module":"灯油の残りの日数（kerosene_days）の試験を行う"},
#  "処理":["残りの量を使用量で割って切り捨てる計算を確かめる","不正入力が ValueError になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest

import kerosene_days


# {"責務":{"KeroseneDaysTest":"kerosene_days_left の計算を unittest で確かめる"},
#  "処理":["割り切れる場合と切り捨てる場合を手計算の値で確かめる","残りなし（0）の境界を確かめる","不正入力の ValueError を確かめる"],
#  "フィールド":{},
#  "補足":["手計算: 10 L ÷ 3 L = 3.33… を切り捨てて 3 日"]}
class KeroseneDaysTest(unittest.TestCase):
    # {"責務":{"test_divide_and_floor":"残りの量を使用量で割って切り捨てる計算を確かめる"},
    #  "処理":["10 L を 3 L で割ると 3 日になることを確かめる","12 L を 3 L で割ると 4 日になることを確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{},"エラー":{}}
    def test_divide_and_floor(self):
        # 手計算: 10 ÷ 3 = 3.33… を切り捨てて 3
        self.assertEqual(kerosene_days.kerosene_days_left(10, 3), 3)
        # 手計算: 12 ÷ 3 = 4 ちょうど
        self.assertEqual(kerosene_days.kerosene_days_left(12, 3), 4)

    # {"責務":{"test_zero_remaining":"残りの量が 0 の境界を確かめる"},
    #  "処理":["残りが 0 なら 0 日になることを確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{},"エラー":{}}
    def test_zero_remaining(self):
        self.assertEqual(kerosene_days.kerosene_days_left(0, 3), 0)

    # {"責務":{"test_invalid_inputs":"不正入力が ValueError になることを確かめる"},
    #  "処理":["使用量が 0 と負の時に拒否することを確かめる","残りの量が負の時に拒否することを確かめる","数でない値を拒否することを確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{},"エラー":{}}
    def test_invalid_inputs(self):
        # 使用量が 0 以下は 0 で割れないので拒否する
        with self.assertRaises(ValueError):
            kerosene_days.kerosene_days_left(10, 0)
        with self.assertRaises(ValueError):
            kerosene_days.kerosene_days_left(10, -1)
        # 残りの量が負は拒否する
        with self.assertRaises(ValueError):
            kerosene_days.kerosene_days_left(-1, 3)
        # 数でない値は拒否する
        with self.assertRaises(ValueError):
            kerosene_days.kerosene_days_left(10, None)


if __name__ == "__main__":
    unittest.main()
