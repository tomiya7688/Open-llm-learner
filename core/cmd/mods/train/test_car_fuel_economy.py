# car_fuel_economy（U4602）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"走行距離と給油量から燃費を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from car_fuel_economy import fuel_economy_km_per_l


class FuelEconomyKmPerLTest(unittest.TestCase):
    # {"責務":{"FuelEconomyKmPerLTest":"fuel_economy_km_per_l の計算結果と拒否する入力を試験する"}}

    # 試験名: 走行距離を給油量で割り、小数第一位に丸める
    def test_divides_and_rounds_to_one_decimal(self):
        self.assertEqual(fuel_economy_km_per_l(300, 20), 15.0)
        # 1 / 3 は 0.333... なので小数第一位で 0.3
        self.assertEqual(fuel_economy_km_per_l(10, 30), 0.3)
        # 10 / 4 = 2.5 は四捨五入で 2.5 のまま
        self.assertEqual(fuel_economy_km_per_l(10, 4), 2.5)
        # 0.15 は小数第一位で 0.2 に四捨五入する
        self.assertEqual(fuel_economy_km_per_l(0.15, 1), 0.2)

    # 給油量が 0 以下、負の距離、bool、非有限の数は ValueError
    def test_rejects_invalid_input(self):
        with self.assertRaises(ValueError):
            fuel_economy_km_per_l(300, 0)
        with self.assertRaises(ValueError):
            fuel_economy_km_per_l(300, -1)
        with self.assertRaises(ValueError):
            fuel_economy_km_per_l(-10, 5)
        with self.assertRaises(ValueError):
            fuel_economy_km_per_l(True, 5)
        with self.assertRaises(ValueError):
            fuel_economy_km_per_l(float("nan"), 5)


if __name__ == "__main__":
    unittest.main()
