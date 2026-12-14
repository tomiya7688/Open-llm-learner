#!/usr/bin/env python3
# 単位換算（U1901）の試験: 基準の換算、温度、種類違いの拒否、未知の単位の拒否、NaN と無限大の拒否、往復の誤差。
# {"責務":{"UnitConvertTest":"convert が設計の仕様どおりに換算し、不正な入力を ValueError にすることを確かめる"},
#  "処理":["長さ・質量・体積・面積の基準の換算を確かめる","温度の換算（0 C = 32 F = 273.15 K）を確かめる","種類の違う単位・未知の単位・NaN・無限大を拒否することを確かめる","各種類の往復の誤差が 1e-9 以内であることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}

import math
import unittest

from unit_convert import convert


# 単位換算の試験を集めたクラス。
# {"責務":{"UnitConvertTest":"換算・温度・拒否・往復の振る舞いを unittest で確かめる"},
#  "処理":["各メソッドが一つの振る舞いを確かめる","数値は assertAlmostEqual で比べる"],
#  "引数":[],"戻り値":[],"副作用":{}}
class UnitConvertTest(unittest.TestCase):

    # 基準の換算（1 inch = 2.54 cm）を確かめる。
    # {"責務":{"test_inch_to_cm":"1 inch が 2.54 cm になることを確かめる"},
    #  "処理":["convert(1, inch, cm) の結果を 2.54 と比べる"],
    #  "引数":[],"戻り値":[],"副作用":{}}
    def test_inch_to_cm(self):
        self.assertAlmostEqual(convert(1, "inch", "cm"), 2.54, places=12)

    # 長さ・質量・体積・面積の基準の換算を確かめる。
    # {"責務":{"test_base_conversions":"各種類の代表的な換算の結果を確かめる"},
    #  "処理":["1 km = 1000 m、1 ft = 0.3048 m、1 mile = 1609.344 m","1 kg = 1000 g、1 lb = 453.59237 g、1 oz = lb / 16","1 l = 1000 ml、1 tbsp = 3 tsp","1 ha = 10000 m2、1 tatami = 1.62 m2、1 m2 = 10.7639... sqft"],
    #  "引数":[],"戻り値":[],"副作用":{}}
    def test_base_conversions(self):
        self.assertAlmostEqual(convert(1, "km", "m"), 1000.0, places=9)
        self.assertAlmostEqual(convert(1, "ft", "m"), 0.3048, places=12)
        self.assertAlmostEqual(convert(1, "mile", "ft"), 5280.0, places=9)
        self.assertAlmostEqual(convert(1, "kg", "g"), 1000.0, places=9)
        self.assertAlmostEqual(convert(1, "lb", "g"), 453.59237, places=9)
        self.assertAlmostEqual(convert(16, "oz", "lb"), 1.0, places=12)
        self.assertAlmostEqual(convert(1, "l", "ml"), 1000.0, places=9)
        self.assertAlmostEqual(convert(1, "tbsp", "tsp"), 3.0, places=9)
        self.assertAlmostEqual(convert(1, "ha", "m2"), 10000.0, places=9)
        self.assertAlmostEqual(convert(1, "tatami", "m2"), 1.62, places=12)
        self.assertAlmostEqual(convert(1, "m2", "sqft"), 1.0 / 0.09290304, places=9)

    # 温度の換算（0 C = 32 F = 273.15 K）を確かめる。
    # {"責務":{"test_temperature":"摂氏・華氏・ケルビンの相互の換算を確かめる"},
    #  "処理":["0 C が 32 F と 273.15 K になることを確かめる","100 C が 212 F になることを確かめる","-40 C と -40 F が等しいことを確かめる","K から C・F への換算を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{}}
    def test_temperature(self):
        self.assertAlmostEqual(convert(0, "C", "F"), 32.0, places=9)
        self.assertAlmostEqual(convert(0, "C", "K"), 273.15, places=9)
        self.assertAlmostEqual(convert(32, "F", "K"), 273.15, places=9)
        self.assertAlmostEqual(convert(100, "C", "F"), 212.0, places=9)
        self.assertAlmostEqual(convert(-40, "C", "F"), -40.0, places=9)
        self.assertAlmostEqual(convert(273.15, "K", "C"), 0.0, places=9)
        self.assertAlmostEqual(convert(273.15, "K", "F"), 32.0, places=9)

    # 同じ単位の間の換算は値を変えないことを確かめる。
    # {"責務":{"test_same_unit":"変換元と変換先が同じ時は値がそのまま返ることを確かめる"},
    #  "処理":["長さ・温度で同じ単位へ換算し、値が変わらないことを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{}}
    def test_same_unit(self):
        self.assertEqual(convert(12.5, "m", "m"), 12.5)
        self.assertEqual(convert(-3.0, "C", "C"), -3.0)

    # 種類の違う単位の換算を ValueError にすることを確かめる。
    # {"責務":{"test_mismatched_kinds":"長さと質量など、種類が違う換算を拒否することを確かめる"},
    #  "処理":["長さから質量、温度から長さ、体積から面積への換算が ValueError になることを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{}}
    def test_mismatched_kinds(self):
        with self.assertRaises(ValueError):
            convert(1, "m", "kg")
        with self.assertRaises(ValueError):
            convert(1, "C", "m")
        with self.assertRaises(ValueError):
            convert(1, "l", "m2")

    # 未知の単位を ValueError にすることを確かめる。
    # {"責務":{"test_unknown_unit":"表にない単位名（変換元・変換先の両方）を拒否することを確かめる"},
    #  "処理":["未知の変換元、未知の変換先、大文字の誤った表記が ValueError になることを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{}}
    def test_unknown_unit(self):
        with self.assertRaises(ValueError):
            convert(1, "furlong", "m")
        with self.assertRaises(ValueError):
            convert(1, "m", "parsec")
        with self.assertRaises(ValueError):
            convert(1, "c", "F")

    # NaN と無限大を ValueError にすることを確かめる。
    # {"責務":{"test_non_finite":"NaN・正の無限大・負の無限大を拒否することを確かめる"},
    #  "処理":["長さ・温度の各単位で NaN と無限大を入力して ValueError になることを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{}}
    def test_non_finite(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                convert(bad, "m", "cm")
            with self.assertRaises(ValueError):
                convert(bad, "C", "F")

    # 数でない値を ValueError にすることを確かめる。
    # {"責務":{"test_not_a_number":"文字列や None の入力を拒否することを確かめる"},
    #  "処理":["文字列と None を入力して ValueError になることを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{}}
    def test_not_a_number(self):
        with self.assertRaises(ValueError):
            convert("abc", "m", "cm")
        with self.assertRaises(ValueError):
            convert(None, "m", "cm")

    # 換算の結果が無限大になる時を ValueError にすることを確かめる。
    # {"責務":{"test_overflow":"有限の入力でも結果が有限にならない時に拒否することを確かめる"},
    #  "処理":["1e308 km を mm に換算すると結果が無限大になり ValueError になることを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{}}
    def test_overflow(self):
        with self.assertRaises(ValueError):
            convert(1e308, "km", "mm")

    # 各種類の往復（A → B → A）の誤差が 1e-9 以内であることを確かめる。
    # {"責務":{"test_round_trip":"換算して戻した値が元の値に 1e-9 以内で一致することを確かめる"},
    #  "処理":["長さ・質量・体積・面積・温度の組み合わせで往復し、誤差を比べる"],
    #  "引数":[],"戻り値":[],"副作用":{}}
    def test_round_trip(self):
        pairs = [
            ("m", "inch", 12.5), ("km", "mile", 3.25), ("mm", "yd", 0.001),
            ("kg", "lb", 7.0), ("g", "oz", 123.456), ("l", "cup", 2.0),
            ("ml", "tsp", 0.5), ("ha", "tatami", 4.0), ("m2", "sqft", 99.0),
            ("C", "F", -17.5), ("F", "K", 451.0), ("K", "C", 300.0),
        ]
        for a, b, value in pairs:
            back = convert(convert(value, a, b), b, a)
            self.assertLessEqual(abs(back - value), 1e-9, (a, b, value))
            self.assertTrue(math.isfinite(back))


if __name__ == "__main__":
    unittest.main()
