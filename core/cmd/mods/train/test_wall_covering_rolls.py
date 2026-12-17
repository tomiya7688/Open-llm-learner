# wall_covering_rolls（U5505）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"壁紙の必要な本数を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from wall_covering_rolls import wall_covering_rolls


class WallCoveringRollsTest(unittest.TestCase):
    # {"責務":{"WallCoveringRollsTest":"wall_covering_rolls の計算結果と拒否する入力を試験する"}}

    # 試験名: (壁 − 開口) × 1.1 ÷ 5.3 を切り上げる式を代表的な値で確かめる
    def test_typical_values(self):
        # 壁 20 m²、開口 0 m²。20 × 1.1 ÷ 5.3 = 4.15... を切り上げて 5 本
        self.assertEqual(wall_covering_rolls(20, 0), 5)
        # 壁 10 m²、開口 2 m²。8 × 1.1 ÷ 5.3 = 1.66... を切り上げて 2 本
        self.assertEqual(wall_covering_rolls(10, 2), 2)

    # 試験名: ちょうど整数になる時は切り上げで増やさない
    def test_exact_integer_not_increased(self):
        # 壁 53 m²、開口 0 m²。53 × 1.1 ÷ 5.3 = 11 ちょうどなので 11 本
        self.assertEqual(wall_covering_rolls(53, 0), 11)

    # 試験名: 開口が壁と同じ面積なら 0 本
    def test_opening_equals_wall(self):
        self.assertEqual(wall_covering_rolls(53, 53), 0)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_negative_and_out_of_range(self):
        # 壁が 0、範囲外（200 超）
        with self.assertRaises(ValueError):
            wall_covering_rolls(0, 0)
        with self.assertRaises(ValueError):
            wall_covering_rolls(201, 0)
        # 開口が負
        with self.assertRaises(ValueError):
            wall_covering_rolls(20, -1)
        # 開口が壁より大きい
        with self.assertRaises(ValueError):
            wall_covering_rolls(10, 11)

    # 試験名: 数値でない・有限でない入力は ValueError
    def test_rejects_non_numeric_and_non_finite(self):
        with self.assertRaises(ValueError):
            wall_covering_rolls(True, 0)
        with self.assertRaises(ValueError):
            wall_covering_rolls("20", 0)
        with self.assertRaises(ValueError):
            wall_covering_rolls(20, float("nan"))

    # 試験名: 結果は整数（本数）
    def test_result_type_and_display(self):
        result = wall_covering_rolls(20, 0)
        self.assertIsInstance(result, int)
        self.assertEqual(str(result), "5")


if __name__ == "__main__":
    unittest.main()
