"""wire_bitnet_quant.run の動作を検証する unittest。

正常系、型違い、キー欠落、入力の不変性を確かめる。
"""

import copy
import unittest

from bitnet_quant import quantize_ternary
from wire_bitnet_quant import OP_NAME, run


class TestWireBitnetQuant(unittest.TestCase):
    # 正常な入力で quantize_ternary と同じ結果が返ることを確かめる
    def test_run_matches_quantize_ternary(self):
        weights = [0.5, -2.0, 0.0, 1.5]
        result = run({"weights": weights})
        self.assertEqual(result, quantize_ternary(weights))

    # 操作名が定義どおりであることを確かめる
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_bitnet_quant_op")

    # dict 以外の入力は TypeError になることを確かめる
    def test_non_dict_params_raises_type_error(self):
        for bad in ([1.0, 2.0], "weights", None, 3):
            with self.subTest(params=bad):
                with self.assertRaises(TypeError):
                    run(bad)

    # weights キーが無い場合は ValueError になることを確かめる
    def test_missing_weights_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})
        with self.assertRaises(ValueError):
            run({"other": [1.0]})

    # 実行後も params の内容が変わらないことを確かめる
    def test_params_are_not_mutated(self):
        params = {"weights": [0.3, -0.7, 2.0]}
        original = copy.deepcopy(params)
        run(params)
        self.assertEqual(params, original)


if __name__ == "__main__":
    unittest.main()
