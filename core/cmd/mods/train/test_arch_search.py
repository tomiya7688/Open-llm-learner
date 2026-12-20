# arch_search（Issue #144）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"構造探索の候補の件数、キー、不正な入力の拒否を試験する"}}
import unittest

from arch_search import candidates


class CandidatesTest(unittest.TestCase):
    # {"責務":{"CandidatesTest":"candidates の件数、辞書のキー、不正な入力の拒否を試験する"}}

    # 試験名: 件数は各入力の件数の積と一致する
    def test_count_equals_product(self):
        names = ["transformer", "mamba", "rwkv"]
        dims = [64, 128]
        layers = [2, 4, 6, 8]
        result = candidates(names, dims, layers)
        self.assertEqual(len(result), len(names) * len(dims) * len(layers))

    # 試験名: 各辞書は arch・d_model・n_layer の三つのキーだけを持つ
    def test_each_dict_has_expected_keys(self):
        result = candidates(["mamba"], [64], [2])
        self.assertEqual(len(result), 1)
        self.assertEqual(set(result[0].keys()), {"arch", "d_model", "n_layer"})
        self.assertEqual(result[0], {"arch": "mamba", "d_model": 64, "n_layer": 2})

    # 試験名: 全組み合わせが重複なく列挙される
    def test_all_combinations_are_unique_and_present(self):
        result = candidates(["a", "b"], [1, 2], [3, 4])
        combos = {(r["arch"], r["d_model"], r["n_layer"]) for r in result}
        self.assertEqual(len(combos), 8)
        self.assertIn(("b", 2, 4), combos)

    # 試験名: arch_names が空なら ValueError
    def test_empty_arch_names_raises(self):
        with self.assertRaises(ValueError):
            candidates([], [64], [2])

    # 試験名: d_models または n_layers が空なら ValueError
    def test_empty_dimension_lists_raise(self):
        with self.assertRaises(ValueError):
            candidates(["mamba"], [], [2])
        with self.assertRaises(ValueError):
            candidates(["mamba"], [64], [])

    # 試験名: d_models の要素が 1 未満なら ValueError
    def test_d_model_below_one_raises(self):
        with self.assertRaises(ValueError):
            candidates(["mamba"], [0], [2])
        with self.assertRaises(ValueError):
            candidates(["mamba"], [64, -1], [2])

    # 試験名: n_layers の要素が 1 未満なら ValueError
    def test_n_layer_below_one_raises(self):
        with self.assertRaises(ValueError):
            candidates(["mamba"], [64], [0])
        with self.assertRaises(ValueError):
            candidates(["mamba"], [64], [2, -3])


if __name__ == "__main__":
    unittest.main()
