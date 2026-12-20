"""split_eval_fixed_seed の試験。

設計書 17.10（R10）の規則（件数、固定シード、入力順、不正入力）を確認する。
"""

import math
import unittest

from eval_split import split_eval_fixed_seed


class SplitEvalFixedSeedTest(unittest.TestCase):
    # 試験用の行を作る。
    def _lines(self, n):
        return [f"line-{i}" for i in range(n)]

    # 件数は round(len * ratio) で、学習側は残りになる。
    def test_count_is_round_of_len_times_ratio(self):
        lines = self._lines(10)
        train, ev = split_eval_fixed_seed(lines, 0.3, 1)
        self.assertEqual(len(ev), 3)
        self.assertEqual(len(train), 7)

    # ratio が 0 なら評価側は空、学習側は全件になる。
    def test_ratio_zero_gives_empty_eval(self):
        lines = self._lines(5)
        train, ev = split_eval_fixed_seed(lines, 0.0, 3)
        self.assertEqual(ev, [])
        self.assertEqual(train, lines)

    # 空の入力は両側とも空になる。
    def test_empty_input(self):
        self.assertEqual(split_eval_fixed_seed([], 0.5, 0), ([], []))

    # 両側を合わせると元の行がちょうど一度ずつ現れる。
    def test_partition_covers_all_lines_once(self):
        lines = self._lines(20)
        train, ev = split_eval_fixed_seed(lines, 0.25, 7)
        self.assertEqual(sorted(train + ev), sorted(lines))
        self.assertEqual(len(set(train) & set(ev)), 0)

    # 両側とも元の入力順を保つ。
    def test_each_side_keeps_input_order(self):
        lines = self._lines(30)
        train, ev = split_eval_fixed_seed(lines, 0.4, 11)
        order = {line: i for i, line in enumerate(lines)}
        self.assertEqual(train, sorted(train, key=order.get))
        self.assertEqual(ev, sorted(ev, key=order.get))

    # 同じ入力と seed なら常に同じ結果になる。
    def test_same_seed_is_deterministic(self):
        lines = self._lines(50)
        a = split_eval_fixed_seed(lines, 0.2, 42)
        b = split_eval_fixed_seed(lines, 0.2, 42)
        self.assertEqual(a, b)

    # seed が違えば評価側の選び方が変わる（十分大きな入力で確かめる）。
    def test_different_seed_changes_selection(self):
        lines = self._lines(100)
        _, ev1 = split_eval_fixed_seed(lines, 0.3, 1)
        _, ev2 = split_eval_fixed_seed(lines, 0.3, 2)
        self.assertNotEqual(ev1, ev2)

    # 入力のリストは変更されない。
    def test_input_not_mutated(self):
        lines = self._lines(8)
        before = list(lines)
        split_eval_fixed_seed(lines, 0.5, 5)
        self.assertEqual(lines, before)

    # ratio が 1 以上・負・NaN・無限大は ValueError。
    def test_ratio_out_of_range_raises_value_error(self):
        lines = self._lines(4)
        for bad in (1, 1.0, 1.5, -0.1, math.nan, math.inf):
            with self.subTest(ratio=bad):
                with self.assertRaises(ValueError):
                    split_eval_fixed_seed(lines, bad, 0)

    # ratio が数でない・bool なら TypeError。
    def test_ratio_wrong_type_raises_type_error(self):
        lines = self._lines(4)
        for bad in ("0.5", None, True):
            with self.subTest(ratio=bad):
                with self.assertRaises(TypeError):
                    split_eval_fixed_seed(lines, bad, 0)

    # lines が list でなければ TypeError。
    def test_lines_not_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            split_eval_fixed_seed(("a", "b"), 0.5, 0)
        with self.assertRaises(TypeError):
            split_eval_fixed_seed("ab", 0.5, 0)

    # lines の要素が str でなければ TypeError。
    def test_lines_element_not_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            split_eval_fixed_seed(["a", 1], 0.5, 0)

    # seed が int でない・bool なら TypeError。
    def test_seed_wrong_type_raises_type_error(self):
        lines = self._lines(4)
        for bad in (1.0, "1", None, True):
            with self.subTest(seed=bad):
                with self.assertRaises(TypeError):
                    split_eval_fixed_seed(lines, 0.5, bad)


if __name__ == "__main__":
    unittest.main()
