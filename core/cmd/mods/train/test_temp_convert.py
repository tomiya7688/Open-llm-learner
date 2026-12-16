# temp_convert（U4402）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"温度換算の値、絶対零度の拒否、入力の検査を試験する"}}
import unittest

from temp_convert import convert_temperature


class ConvertTemperatureTest(unittest.TestCase):
    # {"責務":{"ConvertTemperatureTest":"convert_temperature の換算結果と拒否する入力を試験する"}}

    # 試験名: 摂氏 0 度と華氏 32 度が一致する
    def test_zero_celsius_equals_32_fahrenheit(self):
        from_c = convert_temperature(0, "C")
        from_f = convert_temperature(32, "F")
        self.assertEqual(from_c["F"], 32.0)
        self.assertEqual(from_f["C"], 0.0)

    # 摂氏 100 度はケルビン 373.15、華氏 212 度は摂氏 100 度
    def test_boiling_point(self):
        result = convert_temperature(100, "C")
        self.assertAlmostEqual(result["K"], 373.15)
        self.assertAlmostEqual(result["F"], 212.0)
        self.assertAlmostEqual(convert_temperature(212, "F")["C"], 100.0)

    # 絶対零度（0 K）は摂氏 -273.15 度と華氏 -459.67 度に当たる
    def test_absolute_zero(self):
        self.assertAlmostEqual(convert_temperature(0, "K")["C"], -273.15)
        self.assertAlmostEqual(convert_temperature(-273.15, "C")["K"], 0.0)

    # 絶対零度より低い値は拒否する
    def test_rejects_below_absolute_zero(self):
        with self.assertRaises(ValueError):
            convert_temperature(-273.16, "C")
        with self.assertRaises(ValueError):
            convert_temperature(-0.1, "K")
        with self.assertRaises(ValueError):
            convert_temperature(-459.68, "F")

    # 単位が C・F・K 以外、数でない値、bool、nan は拒否する
    def test_rejects_bad_unit_and_value(self):
        with self.assertRaises(ValueError):
            convert_temperature(10, "R")
        with self.assertRaises(ValueError):
            convert_temperature("10", "C")
        with self.assertRaises(ValueError):
            convert_temperature(True, "C")
        with self.assertRaises(ValueError):
            convert_temperature(float("nan"), "C")


if __name__ == "__main__":
    unittest.main()
