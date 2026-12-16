# charge_time の試験（U4518）。容量を出力と効率で割る計算と、不正入力の ValueError を確かめる。
# {"責務":{"module":"充電の時間の目安（charge_time）の試験を行う"},
#  "処理":["容量を出力と効率で割る計算を確かめる","不正入力が ValueError になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest

import charge_time


# {"責務":{"ChargeTimeTest":"charge_hours の計算を unittest で確かめる"},
#  "処理":["容量を出力と効率で割る計算を手計算の値で確かめる","小数第一位への丸めを確かめる","効率の範囲と不正入力を ValueError として確かめる"],
#  "フィールド":{},
#  "補足":["手計算: 1000 Wh ÷ (100 W × 0.5) = 20.0 時間"]}
class ChargeTimeTest(unittest.TestCase):
    # {"責務":{"test_divide_by_output_and_efficiency":"容量を出力と効率で割る計算を確かめる"},
    #  "処理":["1000 Wh を 100 W・効率 0.5 で割ると 20.0 時間になることを確かめる","効率 1 の時は容量を出力で割ることを確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{},"エラー":{}}
    def test_divide_by_output_and_efficiency(self):
        # 手計算: 1000 ÷ (100 × 0.5) = 20.0
        self.assertEqual(charge_time.charge_hours(1000, 100, 0.5), 20.0)
        # 手計算: 500 ÷ (100 × 1) = 5.0
        self.assertEqual(charge_time.charge_hours(500, 100, 1), 5.0)

    # {"責務":{"test_round_one_decimal":"小数第一位への丸めを確かめる"},
    #  "処理":["1000 ÷ 300 = 3.333… が 3.3 になることを確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{},"エラー":{}}
    def test_round_one_decimal(self):
        # 手計算: 1000 ÷ (300 × 1) = 3.333… を小数第一位に丸めて 3.3
        self.assertEqual(charge_time.charge_hours(1000, 300, 1), 3.3)
        # 手計算: 1000 ÷ (300 × 0.5) = 6.666… を小数第一位に丸めて 6.7
        self.assertEqual(charge_time.charge_hours(1000, 300, 0.5), 6.7)

    # {"責務":{"test_invalid_inputs":"不正入力が ValueError になることを確かめる"},
    #  "処理":["容量と出力が 0 以下の時に拒否することを確かめる","効率が 0 以下と 1 より大きい時に拒否することを確かめる","数でない値を拒否することを確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{},"エラー":{}}
    def test_invalid_inputs(self):
        # 容量と出力は 0 より大きいこと
        with self.assertRaises(ValueError):
            charge_time.charge_hours(0, 100, 0.5)
        with self.assertRaises(ValueError):
            charge_time.charge_hours(1000, 0, 0.5)
        # 効率は 0 より大きく 1 以下の割合のみ（百分率の 80 は拒否する）
        with self.assertRaises(ValueError):
            charge_time.charge_hours(1000, 100, 0)
        with self.assertRaises(ValueError):
            charge_time.charge_hours(1000, 100, 80)
        # 数でない値は拒否する
        with self.assertRaises(ValueError):
            charge_time.charge_hours(1000, 100, "0.5")


if __name__ == "__main__":
    unittest.main()
