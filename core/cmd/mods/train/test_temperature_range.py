# temperature_range（U4813）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"日ごとの気温差、最大の差とその日、最高が低い日の拒否を試験する"}}
import unittest

from temperature_range import temperature_range


class TemperatureRangeTest(unittest.TestCase):
    # {"責務":{"TemperatureRangeTest":"temperature_range の集計結果と拒否する入力を試験する"}}

    # 試験名: 日ごとに最高から最低を引いた差を返す
    def test_daily_difference_is_high_minus_low(self):
        result = temperature_range([(20, 10), (15, 12), (30, 5)])
        self.assertEqual(result["日ごとの差"], [10, 3, 25])

    # 試験名: 最大の差と、その日（1 日目から数える）を返す
    def test_returns_max_difference_and_its_day(self):
        result = temperature_range([(20, 10), (15, 12), (30, 5)])
        self.assertEqual(result["最大の差"], 25)
        self.assertEqual(result["最大の日"], 3)

    # 試験名: 最大の差が同じ日が複数ある時は最初の日を返す
    def test_tie_returns_first_day(self):
        result = temperature_range([(10, 0), (12, 2), (5, -5)])
        self.assertEqual(result["最大の日"], 1)

    # 試験名: 最高が最低より低い日、一覧が空、形の違う組は ValueError
    def test_invalid_input_raises(self):
        with self.assertRaises(ValueError):
            temperature_range([(5, 10)])
        with self.assertRaises(ValueError):
            temperature_range([])
        with self.assertRaises(ValueError):
            temperature_range([(10, 5, 1)])


if __name__ == "__main__":
    unittest.main()
