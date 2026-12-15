# MoE の expert の束ね（moe_stack.py）の試験（U3403）。束ね方の並び、形、拒否の条件を確かめる。
import unittest

import moe_stack


# {"責務":{"StackExpertsTest":"expert の束ね（並び・形）と、入力の拒否（形・数・型・空）を確かめる"}}
class StackExpertsTest(unittest.TestCase):

    # {"責務":{"test_two_experts_order":"二つの 2x2 の expert が、shape [2,2,2] になり、expert 0 の全要素が先に並ぶことを確かめる"}}
    def test_two_experts_order(self):
        e0 = [[1, 2], [3, 4]]
        e1 = [[5, 6], [7, 8]]
        out = moe_stack.stack_experts([e0, e1])
        self.assertEqual(out["shape"], [2, 2, 2])
        self.assertEqual(out["data"], [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0])

    # {"責務":{"test_single_expert":"expert が一つでも shape [1,行数,列数] になり、数が行優先で並ぶことを確かめる"}}
    def test_single_expert(self):
        out = moe_stack.stack_experts([[[0.5, 1.5, 2.5]]])
        self.assertEqual(out["shape"], [1, 1, 3])
        self.assertEqual(out["data"], [0.5, 1.5, 2.5])

    # {"責務":{"test_ints_become_floats":"int の数が float に変換されて返ることを確かめる"}}
    def test_ints_become_floats(self):
        out = moe_stack.stack_experts([[[1, 2]]])
        self.assertTrue(all(type(x) is float for x in out["data"]))

    # {"責務":{"test_input_not_modified":"引数の行列を書き換えないことを確かめる"}}
    def test_input_not_modified(self):
        e0 = [[1, 2], [3, 4]]
        moe_stack.stack_experts([e0, [[5, 6], [7, 8]]])
        self.assertEqual(e0, [[1, 2], [3, 4]])

    # {"責務":{"test_rejects_shape_mismatch_between_experts":"expert ごとの行数・列数が揃わない時に ValueError になることを確かめる"}}
    def test_rejects_shape_mismatch_between_experts(self):
        with self.assertRaises(ValueError):
            moe_stack.stack_experts([[[1, 2], [3, 4]], [[1, 2, 3], [4, 5, 6]]])
        with self.assertRaises(ValueError):
            moe_stack.stack_experts([[[1, 2], [3, 4]], [[1, 2]]])

    # {"責務":{"test_rejects_ragged_rows":"一つの expert の中で行の長さが揃わない時に ValueError になることを確かめる"}}
    def test_rejects_ragged_rows(self):
        with self.assertRaises(ValueError):
            moe_stack.stack_experts([[[1, 2], [3]]])

    # {"責務":{"test_rejects_nan_and_inf":"NaN と無限大を ValueError で拒否することを確かめる"}}
    def test_rejects_nan_and_inf(self):
        for bad in (float("nan"), float("inf"), float("-inf"), 10 ** 400):
            with self.subTest(bad=repr(bad)[:20]):
                with self.assertRaises(ValueError):
                    moe_stack.stack_experts([[[1.0, bad]]])

    # {"責務":{"test_rejects_bool_and_string":"bool と文字列の数を TypeError で拒否することを確かめる"}}
    def test_rejects_bool_and_string(self):
        with self.assertRaises(TypeError):
            moe_stack.stack_experts([[[True, 2]]])
        with self.assertRaises(TypeError):
            moe_stack.stack_experts([[[1, "2"]]])

    # {"責務":{"test_rejects_empty_column":"行が空（空の列）の時に ValueError になり、expert が空でも拒否することを確かめる"}}
    def test_rejects_empty_column(self):
        with self.assertRaises(ValueError):
            moe_stack.stack_experts([[[]]])
        with self.assertRaises(ValueError):
            moe_stack.stack_experts([[]])
        with self.assertRaises(ValueError):
            moe_stack.stack_experts([])

    # {"責務":{"test_rejects_non_list_experts":"experts と expert の形が list・tuple でない時に ValueError になることを確かめる"}}
    def test_rejects_non_list_experts(self):
        with self.assertRaises(ValueError):
            moe_stack.stack_experts("abc")
        with self.assertRaises(ValueError):
            moe_stack.stack_experts([1, 2])


if __name__ == "__main__":
    unittest.main()
