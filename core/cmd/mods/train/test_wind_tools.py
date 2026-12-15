#!/usr/bin/env python3
# 風向と風速の表示（U3602）の試験: 16 方位の区切り・360 度・範囲外・風力階級の境目・不正な入力。
# {"責務":{"WindToolsTest":"wind_tools の方位名と風力階級が設計どおりで、不正な入力を ValueError にすることを確かめる"},
#  "処理":["方位の区切りと 360 度を確かめる","範囲外と不正な数を確かめる","風力階級の境目と範囲外を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wind_tools  # noqa: E402


class WindToolsTest(unittest.TestCase):
    # {"責務":{"WindToolsTest":"風向と風速の表示の試験"},"処理":["方位名と風力階級を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_cardinal_and_intercardinal(self):
        # {"責務":{"test_cardinal_and_intercardinal":"主要な方位の度数が正しい名前になることを確かめる"},"処理":["0・90・180・270 度と中間の方位を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        cases = {0: "N", 45: "NE", 90: "E", 135: "SE", 180: "S", 225: "SW", 270: "W", 315: "NW"}
        for deg, name in cases.items():
            with self.subTest(deg=deg):
                self.assertEqual(wind_tools.direction_name(deg), name)

    def test_sixteen_point_boundaries(self):
        # {"責務":{"test_sixteen_point_boundaries":"16 方位の境目（中心の前後 11.25 度）が正しいことを確かめる"},"処理":["NNE の範囲の両端を確かめる","360 度が北になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(wind_tools.direction_name(11.24), "N")
        self.assertEqual(wind_tools.direction_name(11.25), "NNE")
        self.assertEqual(wind_tools.direction_name(22.5), "NNE")
        self.assertEqual(wind_tools.direction_name(348.74), "NNW")
        self.assertEqual(wind_tools.direction_name(348.75), "N")
        self.assertEqual(wind_tools.direction_name(360), "N")
        self.assertEqual(wind_tools.direction_name(360.0), "N")

    def test_out_of_range_direction_raises(self):
        # {"責務":{"test_out_of_range_direction_raises":"0〜360 の範囲外と不正な数が ValueError になることを確かめる"},"処理":["負の数・360 超え・NaN・無限大・bool・文字列を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        for bad in (-0.1, 360.1, float("nan"), float("inf"), True, "90"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wind_tools.direction_name(bad)

    def test_beaufort_boundaries(self):
        # {"責務":{"test_beaufort_boundaries":"風力階級の境目が正しいことを確かめる"},"処理":["階級 0・1・6・12 の境目を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(wind_tools.beaufort(0), 0)
        self.assertEqual(wind_tools.beaufort(0.29), 0)
        self.assertEqual(wind_tools.beaufort(0.3), 1)
        self.assertEqual(wind_tools.beaufort(10.8), 6)
        self.assertEqual(wind_tools.beaufort(10.79), 5)
        self.assertEqual(wind_tools.beaufort(32.7), 12)
        self.assertEqual(wind_tools.beaufort(100), 12)

    def test_beaufort_invalid_raises(self):
        # {"責務":{"test_beaufort_invalid_raises":"負の風速・NaN・bool・文字列が ValueError になることを確かめる"},"処理":["不正な風速を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        for bad in (-1, float("nan"), float("-inf"), False, "3"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wind_tools.beaufort(bad)


if __name__ == "__main__":
    unittest.main()
