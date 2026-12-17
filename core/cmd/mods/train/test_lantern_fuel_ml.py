# lantern_fuel_ml（U5309）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"ランタンの燃料の量の計算、拒否する入力、結果の単位と表示を試験する"}}
import unittest

from lantern_fuel_ml import lantern_fuel_ml


class LanternFuelMlTest(unittest.TestCase):
    # {"責務":{"LanternFuelMlTest":"lantern_fuel_ml の計算結果、拒否する入力、結果の単位と表示を試験する"}}

    # 試験名: 時間 × 消費量 × 1.1 を整数ミリリットルに切り上げる
    def test_multiplies_and_adds_ten_percent(self):
        # 10 時間 × 5 ミリリットル = 50、× 1.1 = 55
        self.assertEqual(lantern_fuel_ml(10, 5)["ml"], 55)
        # 3 時間 × 7 ミリリットル = 21、× 1.1 = 23.1 を切り上げて 24
        self.assertEqual(lantern_fuel_ml(3, 7)["ml"], 24)
        # 0.5 時間 × 3 ミリリットル = 1.5、× 1.1 = 1.65 を切り上げて 2
        self.assertEqual(lantern_fuel_ml(0.5, 3)["ml"], 2)
        # 10 × 10 = 100、× 1.1 = 110 は誤差で 111 にならない
        self.assertEqual(lantern_fuel_ml(10, 10)["ml"], 110)

    # 試験名: 時間が範囲外、消費量が 1 未満、数値でない入力は ValueError
    def test_rejects_out_of_range_and_invalid(self):
        with self.assertRaises(ValueError):
            lantern_fuel_ml(0, 5)
        with self.assertRaises(ValueError):
            lantern_fuel_ml(-1, 5)
        with self.assertRaises(ValueError):
            lantern_fuel_ml(72.5, 5)
        with self.assertRaises(ValueError):
            lantern_fuel_ml(10, 0.5)
        with self.assertRaises(ValueError):
            lantern_fuel_ml(10, -5)
        with self.assertRaises(ValueError):
            lantern_fuel_ml(True, 5)
        with self.assertRaises(ValueError):
            lantern_fuel_ml(10, float("nan"))

    # 試験名: 時間の上限は受け付け、結果は単位（ミリリットル）の整数と表示の形で返す
    def test_upper_bound_and_result_form(self):
        # 72 時間 × 1 ミリリットル = 72、× 1.1 = 79.2 を切り上げて 80
        result = lantern_fuel_ml(72, 1)
        self.assertEqual(result["ml"], 80)
        self.assertIsInstance(result["ml"], int)
        self.assertEqual(result["unit"], "ミリリットル")
        self.assertEqual(result["text"], "80 ミリリットル")


if __name__ == "__main__":
    unittest.main()
