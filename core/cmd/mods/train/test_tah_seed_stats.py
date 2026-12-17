# tah_seed_stats の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"試行結果の要約、二条件の比較、NaN や不正な入力の拒否を試験する"}}
import math
import unittest

from tah_seed_stats import compare, summarize


class SummarizeTest(unittest.TestCase):
    # {"責務":{"SummarizeTest":"summarize の要約値と拒否する入力を試験する"}}

    # 平均、標本の標準偏差、最小、最大を正しく求める
    def test_basic_summary(self):
        result = summarize([2, 4, 4, 4, 5, 5, 7, 9])
        self.assertEqual(result["n"], 8)
        self.assertAlmostEqual(result["mean"], 5.0)
        # 標本の標準偏差は n−1 で割るため、母集団の 2.0 ではなく約 2.138
        self.assertAlmostEqual(result["stdev"], math.sqrt(32 / 7))
        self.assertEqual(result["min"], 2.0)
        self.assertEqual(result["max"], 9.0)

    # 件数が 1 の時、標準偏差は 0.0（境界）
    def test_single_value_stdev_is_zero(self):
        result = summarize([3.5])
        self.assertEqual(result, {"n": 1, "mean": 3.5, "stdev": 0.0, "min": 3.5, "max": 3.5})

    # 空の列、NaN、無限大は拒否する
    def test_rejects_empty_and_non_finite(self):
        with self.assertRaises(ValueError):
            summarize([])
        with self.assertRaises(ValueError):
            summarize([1.0, float("nan")])
        with self.assertRaises(ValueError):
            summarize([float("inf")])

    # 数の列でない、bool の要素は TypeError にする
    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            summarize(3.0)
        with self.assertRaises(TypeError):
            summarize([1, True])
        with self.assertRaises(TypeError):
            summarize(["1", "2"])


class CompareTest(unittest.TestCase):
    # {"責務":{"CompareTest":"compare の差、合併標準偏差、比と拒否する入力を試験する"}}

    # 平均の差と平均の比を正しく求める
    def test_diff_and_ratio(self):
        result = compare([4.0, 6.0], [1.0, 3.0])
        self.assertAlmostEqual(result["diff_mean"], 3.0)
        self.assertAlmostEqual(result["ratio"], 5.0 / 2.0)
        # 両群の標本分散はどちらも 2.0 なので、合併標準偏差は √2
        self.assertAlmostEqual(result["diff_stdev_pooled"], math.sqrt(2.0))

    # 両群とも 1 件の時、合併標準偏差は 0.0（境界）
    def test_single_items_pooled_zero(self):
        result = compare([2.0], [1.0])
        self.assertEqual(result, {"diff_mean": 1.0, "diff_stdev_pooled": 0.0, "ratio": 2.0})

    # 同じ列どうしの比較は差が 0、比が 1
    def test_same_lists(self):
        result = compare([1.0, 2.0, 3.0], [1.0, 2.0, 3.0])
        self.assertEqual(result["diff_mean"], 0.0)
        self.assertEqual(result["ratio"], 1.0)

    # b の平均が 0 の時は比を計算できないので拒否する
    def test_rejects_zero_mean_b(self):
        with self.assertRaises(ValueError):
            compare([1.0], [-1.0, 1.0])

    # 空の列、NaN、型が違う入力は拒否する
    def test_rejects_bad_inputs(self):
        with self.assertRaises(ValueError):
            compare([], [1.0])
        with self.assertRaises(ValueError):
            compare([float("nan")], [1.0])
        with self.assertRaises(TypeError):
            compare([1.0], "abc")
        with self.assertRaises(TypeError):
            compare([True], [1.0])


if __name__ == "__main__":
    unittest.main()
