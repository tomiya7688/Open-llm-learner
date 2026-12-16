# stair_rise（U4503）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"段数と一段の高さから階段の高さを求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from stair_rise import stair_height


class StairHeightTest(unittest.TestCase):
    # {"責務":{"StairHeightTest":"stair_height の計算結果と拒否する入力を試験する"}}

    # 試験名: 段数に一段の高さを掛けて返す
    def test_steps_times_rise(self):
        # 12 段で一段 18.5 cm なら 222 cm
        self.assertAlmostEqual(stair_height(12, 18.5), 222.0)
        self.assertEqual(stair_height(10, 20), 200)

    # 段数が一未満、または整数でない時は拒否する
    def test_rejects_bad_steps(self):
        with self.assertRaises(ValueError):
            stair_height(0, 20)
        with self.assertRaises(ValueError):
            stair_height(2.5, 20)
        with self.assertRaises(ValueError):
            stair_height(True, 20)

    # 一段の高さが負や数値でない時は拒否する
    def test_rejects_bad_rise(self):
        with self.assertRaises(ValueError):
            stair_height(10, -1)
        with self.assertRaises(ValueError):
            stair_height(10, "20")
