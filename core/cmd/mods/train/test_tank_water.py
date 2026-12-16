# tank_water の試験（U4519）。縦と横と深さの積を 1,000 で割る計算と、不正入力の ValueError を確かめる。
# {"責務":{"module":"水槽の水の量（tank_water）の試験を行う"},
#  "処理":["縦と横と深さの積を千で割る計算を確かめる","不正入力が ValueError になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest

import tank_water


# {"責務":{"TankWaterTest":"tank_water_liters の計算を unittest で確かめる"},
#  "処理":["縦と横と深さの積を千で割る計算を手計算の値で確かめる","不正入力の ValueError を確かめる"],
#  "フィールド":{},
#  "補足":["手計算: 60 × 30 × 30 = 54000 cm3 = 54 L"]}
class TankWaterTest(unittest.TestCase):
    # {"責務":{"test_product_divided_by_thousand":"縦と横と深さの積を千で割る計算を確かめる"},
    #  "処理":["60 × 30 × 30 cm が 54 L になることを確かめる","10 × 10 × 100 cm が 10 L になることを確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{},"エラー":{}}
    def test_product_divided_by_thousand(self):
        # 手計算: 60 × 30 × 30 = 54000 cm3 = 54 L
        self.assertAlmostEqual(tank_water.tank_water_liters(60, 30, 30), 54.0)
        # 手計算: 10 × 10 × 100 = 10000 cm3 = 10 L
        self.assertAlmostEqual(tank_water.tank_water_liters(10, 10, 100), 10.0)

    # {"責務":{"test_invalid_inputs":"不正入力が ValueError になることを確かめる"},
    #  "処理":["寸法が 0 と負の時に拒否することを確かめる","数でない値と bool を拒否することを確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{},"エラー":{}}
    def test_invalid_inputs(self):
        # 寸法は 0 より大きいこと
        with self.assertRaises(ValueError):
            tank_water.tank_water_liters(0, 30, 30)
        with self.assertRaises(ValueError):
            tank_water.tank_water_liters(60, -30, 30)
        # 数でない値と bool は拒否する
        with self.assertRaises(ValueError):
            tank_water.tank_water_liters(60, 30, "30")
        with self.assertRaises(ValueError):
            tank_water.tank_water_liters(True, 30, 30)


if __name__ == "__main__":
    unittest.main()
