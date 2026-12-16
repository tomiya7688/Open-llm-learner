# pot_water の試験（U4520）。円柱の容量から材料を引く計算と、不正入力・材料超過の ValueError を確かめる。
# {"責務":{"module":"鍋の水の量（pot_water）の試験を行う"},
#  "処理":["円柱の容量から材料を引く計算を確かめる","材料が容量を超える時と不正入力が ValueError になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import math
import unittest

import pot_water


# {"責務":{"PotWaterTest":"pot_water_liters の計算を unittest で確かめる"},
#  "処理":["円柱の容量から材料を引く計算を手計算の値で確かめる","材料が容量を超える時の拒否を確かめる","不正入力の ValueError を確かめる"],
#  "フィールド":{},
#  "補足":["手計算: 直径 20 cm・深さ 10 cm の円柱は π × 10² × 10 = 1000π cm3 ≒ 3.14159 L"]}
class PotWaterTest(unittest.TestCase):
    # {"責務":{"test_cylinder_minus_material":"円柱の容量から材料の量を引く計算を確かめる"},
    #  "処理":["直径 20 cm・深さ 10 cm の鍋から 1 L の材料を引くと π − 1 L になることを確かめる","材料なし（0 L）の時は容量そのものになることを確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{},"エラー":{}}
    def test_cylinder_minus_material(self):
        # 手計算: 容量 = π × 10² × 10 / 1000 = π L、材料 1 L を引く
        self.assertAlmostEqual(pot_water.pot_water_liters(20, 10, 1), math.pi - 1)
        # 材料なしの時は容量そのもの
        self.assertAlmostEqual(pot_water.pot_water_liters(20, 10, 0), math.pi)

    # {"責務":{"test_material_over_capacity":"材料の量が容量を超える時の拒否を確かめる"},
    #  "処理":["容量 π L の鍋に 4 L の材料を入れると ValueError になることを確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{},"エラー":{}}
    def test_material_over_capacity(self):
        with self.assertRaises(ValueError):
            pot_water.pot_water_liters(20, 10, 4)

    # {"責務":{"test_invalid_inputs":"不正入力が ValueError になることを確かめる"},
    #  "処理":["直径と深さが 0 以下の時に拒否することを確かめる","材料の量が負の時に拒否することを確かめる","数でない値を拒否することを確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{},"エラー":{}}
    def test_invalid_inputs(self):
        # 直径と深さは 0 より大きいこと
        with self.assertRaises(ValueError):
            pot_water.pot_water_liters(0, 10, 1)
        with self.assertRaises(ValueError):
            pot_water.pot_water_liters(20, -10, 1)
        # 材料の量は負を拒否する
        with self.assertRaises(ValueError):
            pot_water.pot_water_liters(20, 10, -1)
        # 数でない値は拒否する
        with self.assertRaises(ValueError):
            pot_water.pot_water_liters(20, 10, None)


if __name__ == "__main__":
    unittest.main()
