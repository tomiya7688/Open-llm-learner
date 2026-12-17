# neo_stats の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"要約と比較の計算、丸め、件数の境界、不正な型と値、空の列を試験する"}}
import unittest

from neo_stats import compare, summarize


class SummarizeTest(unittest.TestCase):
    # {"責務":{"SummarizeTest":"summarize の計算結果と拒否する入力を試験する"}}

    # 試験名: 平均と標本の標準偏差を求める
    def test_mean_and_sample_stdev(self):
        self.assertEqual(summarize([1, 2, 3, 4]), {"n": 4, "mean": 2.5, "stdev": 1.291})

    # 試験名: 件数が 1 の時は標準偏差が 0.0 になる
    def test_single_value_has_zero_stdev(self):
        self.assertEqual(summarize([3.5]), {"n": 1, "mean": 3.5, "stdev": 0.0})

    # 試験名: 同じ値の列は標準偏差が 0.0 になる
    def test_identical_values_have_zero_stdev(self):
        self.assertEqual(summarize([2.0, 2.0, 2.0]), {"n": 3, "mean": 2.0, "stdev": 0.0})

    # 試験名: 平均と標準偏差は小数第 4 位に丸める
    def test_rounds_to_four_decimals(self):
        result = summarize([1, 2, 2])
        self.assertEqual(result["mean"], 1.6667)
        self.assertEqual(result["stdev"], 0.5774)

    # 試験名: 空の列は ValueError になる
    def test_empty_list_raises_value_error(self):
        with self.assertRaises(ValueError):
            summarize([])

    # 試験名: NaN と無限大を含む列は ValueError になる
    def test_non_finite_values_raise_value_error(self):
        for bad in [[1.0, float("nan")], [float("inf"), 2.0]]:
            with self.subTest(values=bad):
                with self.assertRaises(ValueError):
                    summarize(bad)

    # 試験名: list でない入力と、要素が数でない・bool を含む列は TypeError になる
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            summarize((1.0, 2.0))
        with self.assertRaises(TypeError):
            summarize([1.0, "2"])
        with self.assertRaises(TypeError):
            summarize([True, 2.0])


class CompareTest(unittest.TestCase):
    # {"責務":{"CompareTest":"compare の差と合併標準偏差、拒否する入力を試験する"}}

    # 試験名: 平均の差（a − b）と合併標準偏差を求める
    def test_diff_and_pooled_stdev(self):
        # a の平均 3、b の平均 1。どちらの標本の分散も 1 なので、合併標準偏差も 1
        self.assertEqual(compare([2, 3, 4], [0, 1, 2]), {"diff": 2.0, "pooled_stdev": 1.0})

    # 試験名: 差が負になる時も符号を保つ
    def test_negative_diff(self):
        self.assertEqual(compare([0, 1], [2, 3]), {"diff": -2.0, "pooled_stdev": 0.7071})

    # 試験名: 同じ列を比べると差は 0.0 になる
    def test_same_list_has_zero_diff(self):
        self.assertEqual(compare([1, 5, 9], [1, 5, 9])["diff"], 0.0)

    # 試験名: 2 件ずつの列の合併標準偏差は、件数の重みで求まる
    def test_pooled_stdev_weights_by_count(self):
        # a: 分散 0、件数 2。b: 標本の分散 1、件数 3。(1·0 + 2·1) ÷ 3 の平方根
        result = compare([5, 5], [0, 1, 2])
        self.assertEqual(result["pooled_stdev"], round((2 / 3) ** 0.5, 4))

    # 試験名: 件数が 2 未満の列は ValueError になる
    def test_too_few_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            compare([1.0], [1.0, 2.0])
        with self.assertRaises(ValueError):
            compare([1.0, 2.0], [])

    # 試験名: 空の列は ValueError になる
    def test_empty_lists_raise_value_error(self):
        with self.assertRaises(ValueError):
            compare([], [])

    # 試験名: NaN を含む列は ValueError になる
    def test_non_finite_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            compare([1.0, float("nan")], [1.0, 2.0])

    # 試験名: list でない入力と、要素が数でない列は TypeError になる
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            compare(None, [1.0, 2.0])
        with self.assertRaises(TypeError):
            compare([1.0, 2.0], [1.0, "x"])
