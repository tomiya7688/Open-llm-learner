# solar_yield（U4607）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"発電量の計算と、範囲外の入力の拒否を試験する"}}
import unittest

from solar_yield import solar_yield_kwh


class SolarYieldKwhTest(unittest.TestCase):
    # {"責務":{"SolarYieldKwhTest":"solar_yield_kwh の計算結果と拒否する入力を試験する"}}

    # 試験名: 枚数と出力と時間の積に効率を掛けて kWh にする
    def test_multiplies_and_converts_to_kwh(self):
        # 10 枚 × 300 W × 4 時間 × 0.8 = 9600 Wh = 9.6 kWh
        self.assertEqual(solar_yield_kwh(10, 300, 4, 0.8), 9.6)
        # 効率 1 の時は積そのもの: 2 × 250 × 5 / 1000 = 2.5 kWh
        self.assertEqual(solar_yield_kwh(2, 250, 5, 1), 2.5)

    # 日照時間が 0 の時は発電量も 0
    def test_zero_sun_hours_gives_zero(self):
        self.assertEqual(solar_yield_kwh(4, 300, 0, 0.8), 0.0)

    # 範囲外の入力と、効率に既定値が無いことを拒否する
    def test_rejects_out_of_range_inputs(self):
        with self.assertRaises(ValueError):
            solar_yield_kwh(0, 300, 4, 0.8)
        with self.assertRaises(ValueError):
            solar_yield_kwh(10, 0, 4, 0.8)
        with self.assertRaises(ValueError):
            solar_yield_kwh(10, 300, -1, 0.8)
        with self.assertRaises(ValueError):
            solar_yield_kwh(10, 300, 4, 1.5)
        with self.assertRaises(TypeError):
            solar_yield_kwh(10, 300, 4)


if __name__ == "__main__":
    unittest.main()
