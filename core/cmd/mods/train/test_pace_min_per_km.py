# pace_min_per_km（U5409）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"ジョギングのペースの計算、範囲外の拒否、結果の型と表示を試験する"}}
import unittest

from pace_min_per_km import pace_min_per_km


class PaceMinPerKmTest(unittest.TestCase):
    # {"責務":{"PaceMinPerKmTest":"pace_min_per_km の計算結果と拒否する入力を試験する"}}

    # 試験名: 代表的な値で総秒数と分・秒が求まる
    def test_representative_values(self):
        result = pace_min_per_km(30, 5)  # 30 分で 5 km → 1 km 6 分
        self.assertEqual(result["総秒数"], 360)
        self.assertEqual((result["分"], result["秒"]), (6, 0))
        result = pace_min_per_km(25, 4.5)  # 1500 ÷ 4.5 = 333.33… → 333 秒
        self.assertEqual(result["総秒数"], 333)
        self.assertEqual((result["分"], result["秒"]), (5, 33))
        result = pace_min_per_km(1, 100)  # 60 ÷ 100 = 0.6 → 1 秒
        self.assertEqual(result["総秒数"], 1)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_negative_and_out_of_range(self):
        with self.assertRaises(ValueError):
            pace_min_per_km(-30, 5)
        with self.assertRaises(ValueError):
            pace_min_per_km(0, 5)
        with self.assertRaises(ValueError):
            pace_min_per_km(1441, 5)
        with self.assertRaises(ValueError):
            pace_min_per_km(30, 0)
        with self.assertRaises(ValueError):
            pace_min_per_km(30, 100.1)
        with self.assertRaises(ValueError):
            pace_min_per_km(30, True)

    # 試験名: 結果の型と表示の形（分と秒）を確かめる
    def test_result_type_and_display(self):
        result = pace_min_per_km(30, 5)
        self.assertIsInstance(result["総秒数"], int)
        self.assertIsInstance(result["秒"], int)
        self.assertEqual(result["表示"], "6分00秒/km")
        self.assertEqual(pace_min_per_km(25, 4.5)["表示"], "5分33秒/km")


if __name__ == "__main__":
    unittest.main()
