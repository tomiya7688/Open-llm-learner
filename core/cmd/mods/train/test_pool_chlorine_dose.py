# pool_chlorine_dose（U5010）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"プールの塩素量を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from pool_chlorine_dose import pool_chlorine_dose


class PoolChlorineDoseTest(unittest.TestCase):
    # {"責務":{"PoolChlorineDoseTest":"pool_chlorine_dose の計算結果、単位と表示の形、拒否する入力を試験する"}}

    # 試験名: 必要な量は水量に濃度の差を掛けて求める
    def test_dose_formula(self):
        # 水量 100 m3、現在 0.5 ppm、目標 1.5 ppm なら差 1.0 ppm で 100.0 g
        self.assertEqual(pool_chlorine_dose(100, 0.5, 1.5), {"塩素の量": 100.0})

    # 試験名: 単位（グラム）と表示の形（塩素の量のキー、小数第一位）を確かめる
    def test_output_shape_and_unit(self):
        result = pool_chlorine_dose(12.5, 0.2, 1.0)
        self.assertEqual(set(result.keys()), {"塩素の量"})
        # 12.5 × 0.8 = 10.0 g
        self.assertEqual(result["塩素の量"], 10.0)
        # 3 × 0.33 = 0.99 → 小数第一位で 1.0
        self.assertEqual(pool_chlorine_dose(3, 0, 0.33)["塩素の量"], 1.0)

    # 試験名: 目標が現在以下の時は塩素を加えない（0 グラム）
    def test_no_dose_when_target_not_above_current(self):
        self.assertEqual(pool_chlorine_dose(100, 1.5, 1.0), {"塩素の量": 0.0})
        self.assertEqual(pool_chlorine_dose(100, 1.0, 1.0), {"塩素の量": 0.0})

    # 試験名: 水量が 0 以下の時は ValueError にする
    def test_rejects_non_positive_volume(self):
        with self.assertRaises(ValueError):
            pool_chlorine_dose(0, 0.5, 1.0)
        with self.assertRaises(ValueError):
            pool_chlorine_dose(-100, 0.5, 1.0)

    # 試験名: 濃度が負や数値でない時は ValueError にする
    def test_rejects_bad_concentration(self):
        with self.assertRaises(ValueError):
            pool_chlorine_dose(100, -0.5, 1.0)
        with self.assertRaises(ValueError):
            pool_chlorine_dose(100, 0.5, -1.0)
        with self.assertRaises(ValueError):
            pool_chlorine_dose(100, "0.5", 1.0)


if __name__ == "__main__":
    unittest.main()
