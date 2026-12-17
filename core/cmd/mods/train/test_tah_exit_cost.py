# tah_exit_cost の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"早期終了の計算量の比と省ける割合、入力の検査を試験する"}}
import unittest

from tah_exit_cost import exit_cost_ratio


class ExitCostRatioTest(unittest.TestCase):
    # {"責務":{"ExitCostRatioTest":"exit_cost_ratio の計算結果と拒否する入力を試験する"}}

    # 試験名: 早期終了なしは比 1.0・省く割合 0.0
    def test_none_means_full_cost(self):
        self.assertEqual(exit_cost_ratio(12, None), {"ratio": 1.0, "saved_fraction": 0.0})

    # 試験名: 通常の値で比と省く割合を求める（和が 1 になる）
    def test_normal_exit(self):
        result = exit_cost_ratio(12, 9)
        self.assertAlmostEqual(result["ratio"], 0.75)
        self.assertAlmostEqual(result["saved_fraction"], 0.25)
        self.assertAlmostEqual(result["ratio"] + result["saved_fraction"], 1.0)

    # 試験名: 終了層が総層数と同じなら、省く割合は 0 になる（境界）
    def test_exit_at_last_layer(self):
        result = exit_cost_ratio(8, 8)
        self.assertEqual(result["ratio"], 1.0)
        self.assertEqual(result["saved_fraction"], 0.0)

    # 試験名: 終了層が 1 なら、省く割合が最大になる（境界）
    def test_exit_at_first_layer(self):
        result = exit_cost_ratio(4, 1)
        self.assertAlmostEqual(result["ratio"], 0.25)
        self.assertAlmostEqual(result["saved_fraction"], 0.75)

    # 試験名: 範囲外の終了層（0 や総層数超え）は ValueError
    def test_out_of_range_rejected(self):
        with self.assertRaises(ValueError):
            exit_cost_ratio(4, 0)
        with self.assertRaises(ValueError):
            exit_cost_ratio(4, 5)
        with self.assertRaises(ValueError):
            exit_cost_ratio(0, None)

    # 試験名: 整数でない値（小数・bool・文字列）は TypeError
    def test_non_int_rejected(self):
        with self.assertRaises(TypeError):
            exit_cost_ratio(4, 2.0)
        with self.assertRaises(TypeError):
            exit_cost_ratio(4, True)
        with self.assertRaises(TypeError):
            exit_cost_ratio("4", None)


if __name__ == "__main__":
    unittest.main()
