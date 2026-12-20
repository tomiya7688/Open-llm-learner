"""wire_grad_accum.run（utility_grad_accum_op）の単体試験。"""

import unittest

import wire_grad_accum
from wire_grad_accum import run


class WireGradAccumTest(unittest.TestCase):
    # 正常: 操作名が仕様どおりの文字列である。
    def test_op_name(self):
        self.assertEqual(wire_grad_accum.OP_NAME, "utility_grad_accum_op")

    # 正常: 割り切れる場合は積み上げ回数と実効バッチが目標と一致する。
    def test_exact_division(self):
        self.assertEqual(run({"micro_batch": 4, "target_batch": 32}), {"accum": 8, "effective": 32})

    # 正常: 割り切れない場合は切り上げ、実効バッチは目標以上になる。
    def test_rounds_up_when_not_divisible(self):
        self.assertEqual(run({"micro_batch": 3, "target_batch": 10}), {"accum": 4, "effective": 12})

    # 境界: micro が目標より大きい場合は 1 回の積み上げになる。
    def test_micro_larger_than_target(self):
        self.assertEqual(run({"micro_batch": 10, "target_batch": 3}), {"accum": 1, "effective": 10})

    # 正常: 余分な鍵があっても無視し、必要な値だけで計算する。
    def test_extra_keys_are_ignored(self):
        self.assertEqual(run({"micro_batch": 2, "target_batch": 5, "note": "x"}), {"accum": 3, "effective": 6})

    # 異常: dict でない入力は TypeError にする。
    def test_non_dict_params_raise_type_error(self):
        with self.assertRaises(TypeError):
            run([("micro_batch", 2), ("target_batch", 4)])

    # 異常: 必須の鍵が欠けていれば ValueError にし、欠けた名前を示す。
    def test_missing_key_raises_value_error(self):
        with self.assertRaisesRegex(ValueError, "target_batch"):
            run({"micro_batch": 2})

    # 異常: 値が int でない時は plan_grad_accum の TypeError をそのまま伝える。
    def test_non_int_value_raises_type_error(self):
        with self.assertRaises(TypeError):
            run({"micro_batch": "4", "target_batch": 8})

    # 異常: bool は int の部分型だが拒否され、TypeError になる。
    def test_bool_value_raises_type_error(self):
        with self.assertRaises(TypeError):
            run({"micro_batch": True, "target_batch": 8})

    # 異常: 1 未満の値は plan_grad_accum の ValueError をそのまま伝える。
    def test_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"micro_batch": 0, "target_batch": 8})

    # 副作用: 入力の辞書は変更されない。
    def test_params_not_mutated(self):
        params = {"micro_batch": 3, "target_batch": 10}
        run(params)
        self.assertEqual(params, {"micro_batch": 3, "target_batch": 10})


if __name__ == "__main__":
    unittest.main()
