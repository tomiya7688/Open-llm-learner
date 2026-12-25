"""causal_check モジュールの単体試験。"""

import unittest

from causal_check import (
    check_causal_mask,
    check_prefix_invariance,
    check_state_continuation,
    explain,
)


def prefix_sum(seq):
    # 因果的な累積和: i 番目の出力は先頭から i 番目までの和
    out = []
    total = 0
    for x in seq:
        total += x
        out.append(total)
    return out


def bidirectional_sum(seq):
    # 非因果的な関数: 全体の和を全位置に返すため未来の入力に依存する
    total = sum(seq)
    return [total for _ in seq]


class CheckCausalMaskTest(unittest.TestCase):
    # 因果マスク検査の成功・失敗・例外経路を確認する

    def test_lower_triangular_passes(self):
        m = [[1, 0, 0], [2, 3, 0], [4, 5, 6]]
        self.assertTrue(check_causal_mask(m))

    def test_upper_entry_fails(self):
        m = [[1, 0], [2, 3]]
        m[0][1] = 7
        self.assertFalse(check_causal_mask(m))

    def test_diagonal_nonzero_is_allowed(self):
        # 対角成分は現在位置の情報なので 0 でなくてよい
        m = [[5, 0], [1, 9]]
        self.assertTrue(check_causal_mask(m))

    def test_empty_matrix_passes(self):
        self.assertTrue(check_causal_mask([]))

    def test_non_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_causal_mask("abc")

    def test_row_not_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_causal_mask([[1, 0], (0, 1)])

    def test_non_square_raises_value_error(self):
        with self.assertRaises(ValueError):
            check_causal_mask([[1, 0, 0], [0, 1, 0]])


class CheckPrefixInvarianceTest(unittest.TestCase):
    # プレフィックス不変性検査の成功・失敗・例外経路を確認する

    def test_causal_prefix_sum_passes(self):
        self.assertTrue(check_prefix_invariance(prefix_sum, [1, 2, 3, 4], 2))

    def test_bidirectional_fails(self):
        self.assertFalse(check_prefix_invariance(bidirectional_sum, [1, 2, 3, 4], 2))

    def test_cut_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            check_prefix_invariance(prefix_sum, [1, 2, 3], 0)

    def test_cut_equal_length_raises_value_error(self):
        with self.assertRaises(ValueError):
            check_prefix_invariance(prefix_sum, [1, 2, 3], 3)

    def test_cut_not_int_raises_value_error(self):
        with self.assertRaises(ValueError):
            check_prefix_invariance(prefix_sum, [1, 2, 3], 1.0)

    def test_seq_not_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_prefix_invariance(prefix_sum, (1, 2, 3), 1)


class CheckStateContinuationTest(unittest.TestCase):
    # 状態継続性検査の成功・失敗・例外経路を確認する

    def test_causal_prefix_sum_split_passes(self):
        # 累積和は先頭の状態を引き継げば分割しても一致する
        def run_split(prefix, rest):
            head = prefix_sum(prefix)
            carry = head[-1] if head else 0
            tail = []
            for x in rest:
                carry += x
                tail.append(carry)
            return head + tail

        self.assertTrue(check_state_continuation(prefix_sum, run_split, [1, 2, 3, 4], 2))

    def test_state_reset_fails(self):
        # 分割時に状態を初期化すると後半の出力がずれる
        def run_split(prefix, rest):
            return prefix_sum(prefix) + prefix_sum(rest)

        self.assertFalse(check_state_continuation(prefix_sum, run_split, [1, 2, 3, 4], 2))

    def test_float_within_tolerance_passes(self):
        def full(seq):
            return [0.1 + 0.2 for _ in seq]

        def split(prefix, rest):
            return [0.3 for _ in prefix + rest]

        self.assertTrue(check_state_continuation(full, split, [1, 2], 1))

    def test_length_mismatch_returns_false(self):
        def full(seq):
            return list(seq)

        def split(prefix, rest):
            return list(prefix)

        self.assertFalse(check_state_continuation(full, split, [1, 2, 3], 1))

    def test_cut_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            check_state_continuation(prefix_sum, prefix_sum, [1, 2], 2)


class ExplainTest(unittest.TestCase):
    # 説明文の生成と例外経路を確認する

    def test_each_kind_has_message_for_success_and_failure(self):
        for kind in ("causal", "prefix", "state"):
            ok_msg = explain(kind, True)
            ng_msg = explain(kind, False)
            self.assertIsInstance(ok_msg, str)
            self.assertIsInstance(ng_msg, str)
            self.assertNotEqual(ok_msg, ng_msg)

    def test_unknown_kind_raises_value_error(self):
        with self.assertRaises(ValueError):
            explain("unknown", True)

    def test_non_string_kind_raises_type_error(self):
        with self.assertRaises(TypeError):
            explain(1, True)

    def test_non_bool_ok_raises_type_error(self):
        with self.assertRaises(TypeError):
            explain("causal", 1)


if __name__ == "__main__":
    unittest.main()
