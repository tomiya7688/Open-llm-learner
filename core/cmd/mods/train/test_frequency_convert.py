# frequency_convert（U4814）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"単位のヘルツ換算、波長の計算、未知の単位と不正な周波数の拒否を試験する"}}
import unittest

from frequency_convert import frequency_convert


class FrequencyConvertTest(unittest.TestCase):
    # {"責務":{"FrequencyConvertTest":"frequency_convert の換算結果と拒否する入力を試験する"}}

    # 試験名: 単位を Hz に直す
    def test_unit_converted_to_hz(self):
        self.assertEqual(frequency_convert(2, "kHz")["ヘルツ"], 2000.0)
        self.assertEqual(frequency_convert(3, "MHz")["ヘルツ"], 3000000.0)
        self.assertEqual(frequency_convert(2.4, "GHz")["ヘルツ"], 2400000000.0)

    # 試験名: 波長は光速を周波数で割った値（メートル）になる
    def test_wavelength_is_light_speed_over_frequency(self):
        # 1 MHz の波長は 299.792458 メートル
        result = frequency_convert(1, "MHz")
        self.assertAlmostEqual(result["波長"], 299.792458, places=6)
        # 2.4 GHz の波長は約 0.124913524 メートル
        result = frequency_convert(2.4, "GHz")
        self.assertAlmostEqual(result["波長"], 0.124913524, places=9)

    # 試験名: 未知の単位、0 以下の周波数、数値でない値は ValueError
    def test_unknown_unit_or_invalid_value_raises(self):
        with self.assertRaises(ValueError):
            frequency_convert(1, "Hz")
        with self.assertRaises(ValueError):
            frequency_convert(1, None)
        with self.assertRaises(ValueError):
            frequency_convert(0, "kHz")
        with self.assertRaises(ValueError):
            frequency_convert("1", "kHz")


if __name__ == "__main__":
    unittest.main()
