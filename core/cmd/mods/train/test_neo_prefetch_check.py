# neo_prefetch_check の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_prefetch_check import hit_rate
from neo_prefetch_plan import prefetch_plan


# {"責務":{"PrefetchCheckTest":"hit_rate の的中率、空の先読み、範囲外・不正な入力の扱いを確かめる"},
#  "処理":["実際の先読み計画で全て的中・一部的中の割合を確かめる","空の先読みは 0.0 になることを確かめる","範囲外の at_step・型違い・鍵の欠落が例外になることを確かめる"]}
class PrefetchCheckTest(unittest.TestCase):
    # 正常: 全ての先読みが次の使用と一致すれば 1.0
    def test_all_hits(self):
        use_sequence = [0, 1, 2, 3]
        plan = prefetch_plan(use_sequence, 1)
        self.assertEqual(hit_rate(plan, use_sequence), 1.0)

    # 正常: 一部だけ一致する時は的中数 ÷ 先読みの数（2 ÷ 3 = 0.6667）
    def test_partial_hits_rounded(self):
        # 計画は予測の列 [0,1,2,3] から作り、実際の使用順 [0,1,5,3] と比べる
        plan = prefetch_plan([0, 1, 2, 3], 1)
        actual_sequence = [0, 1, 5, 3]
        self.assertEqual(hit_rate(plan, actual_sequence), 0.6667)

    # 空: 先読みが空なら 0.0
    def test_empty_prefetch_gives_zero(self):
        self.assertEqual(hit_rate([], [0, 1]), 0.0)

    # 空: 使用順が空でも先読みが空なら 0.0
    def test_empty_both_gives_zero(self):
        self.assertEqual(hit_rate([], []), 0.0)

    # 不正: at_step が使用順の範囲外（次の使用が無い）なら ValueError
    def test_out_of_range_at_step_raises_value_error(self):
        with self.assertRaises(ValueError):
            hit_rate([{"at_step": 1, "prefetch": 0}], [0, 1])

    # 不正: 負の at_step は ValueError
    def test_negative_at_step_raises_value_error(self):
        with self.assertRaises(ValueError):
            hit_rate([{"at_step": -1, "prefetch": 0}], [0, 1])

    # 不正: 先読みの要素に鍵が無ければ ValueError
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            hit_rate([{"at_step": 0}], [0, 1])

    # 不正: prefetch が配列でなければ TypeError
    def test_non_list_prefetch_raises_type_error(self):
        with self.assertRaises(TypeError):
            hit_rate({"at_step": 0, "prefetch": 1}, [0, 1])

    # 不正: use_sequence の要素が整数でなければ TypeError
    def test_non_int_sequence_raises_type_error(self):
        with self.assertRaises(TypeError):
            hit_rate([], ["a"])


if __name__ == "__main__":
    unittest.main()
