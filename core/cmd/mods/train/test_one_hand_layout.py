#!/usr/bin/env python3
# 片手向けの操作の配置（one_hand_layout.order_one_hand_actions）の試験。優先度順、同順位の安定性、左右の反転、各拒否条件を確かめる。
# {"責務":{"OneHandLayoutTest":"操作の並びと利き手による反転、入力の拒否条件が設計どおりであることを確かめる"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import one_hand_layout  # noqa: E402


# 試験用の操作を作る短い関数（名前と優先度だけの辞書）
def act(name, priority):
    return {"name": name, "priority": priority}


class OneHandLayoutTest(unittest.TestCase):
    # {"責務":{"test_priority_order":"優先度の高い順に並ぶことを確かめる"}}
    def test_priority_order(self):
        actions = [act("a", 1), act("b", 5), act("c", 3)]
        self.assertEqual(one_hand_layout.order_one_hand_actions(actions, "right"), ["b", "c", "a"])

    # {"責務":{"test_stable_same_priority":"同じ優先度は入力の順を保つことを確かめる"}}
    def test_stable_same_priority(self):
        actions = [act("x", 2), act("y", 2), act("z", 7), act("w", 2)]
        self.assertEqual(one_hand_layout.order_one_hand_actions(actions, "right"), ["z", "x", "y", "w"])

    # {"責務":{"test_left_reverses":"利き手が左のとき、右利きの並びを反転することを確かめる"}}
    def test_left_reverses(self):
        actions = [act("a", 1), act("b", 5), act("c", 3)]
        right = one_hand_layout.order_one_hand_actions(actions, "right")
        left = one_hand_layout.order_one_hand_actions(actions, "left")
        self.assertEqual(left, list(reversed(right)))
        self.assertEqual(left, ["a", "c", "b"])

    # {"責務":{"test_left_reverses_same_priority":"同順位の並びも、左では反転して返ることを確かめる"}}
    def test_left_reverses_same_priority(self):
        actions = [act("p", 0), act("q", 0), act("r", 0)]
        self.assertEqual(one_hand_layout.order_one_hand_actions(actions, "right"), ["p", "q", "r"])
        self.assertEqual(one_hand_layout.order_one_hand_actions(actions, "left"), ["r", "q", "p"])

    # {"責務":{"test_empty_list":"空の列は空の列を返すことを確かめる"}}
    def test_empty_list(self):
        self.assertEqual(one_hand_layout.order_one_hand_actions([], "right"), [])
        self.assertEqual(one_hand_layout.order_one_hand_actions([], "left"), [])

    # {"責務":{"test_input_not_mutated":"入力の列が並べ替えで変わらないことを確かめる"}}
    def test_input_not_mutated(self):
        actions = [act("a", 1), act("b", 5)]
        one_hand_layout.order_one_hand_actions(actions, "left")
        self.assertEqual(actions, [act("a", 1), act("b", 5)])

    # {"責務":{"test_bad_handedness":"利き手が right/left 以外のとき拒否することを確かめる"}}
    def test_bad_handedness(self):
        actions = [act("a", 1)]
        for bad in ["Right", "middle", "", None, 0, ["right"]]:
            with self.subTest(handedness=bad):
                with self.assertRaises(ValueError):
                    one_hand_layout.order_one_hand_actions(actions, bad)

    # {"責務":{"test_bad_name":"名前が空・非文字列のとき拒否することを確かめる"}}
    def test_bad_name(self):
        for bad in ["", None, 1, ["a"]]:
            with self.subTest(name=bad):
                with self.assertRaises(ValueError):
                    one_hand_layout.order_one_hand_actions([act(bad, 1)], "right")

    # {"責務":{"test_missing_keys":"name または priority が無いとき拒否することを確かめる"}}
    def test_missing_keys(self):
        with self.assertRaises(ValueError):
            one_hand_layout.order_one_hand_actions([{"name": "a"}], "right")
        with self.assertRaises(ValueError):
            one_hand_layout.order_one_hand_actions([{"priority": 1}], "right")

    # {"責務":{"test_duplicate_name":"名前が重複するとき拒否することを確かめる"}}
    def test_duplicate_name(self):
        with self.assertRaises(ValueError):
            one_hand_layout.order_one_hand_actions([act("a", 1), act("a", 2)], "left")

    # {"責務":{"test_bad_priority":"優先度が整数でない・負・真偽値のとき拒否することを確かめる"}}
    def test_bad_priority(self):
        for bad in [1.0, "1", None, -1, True, False]:
            with self.subTest(priority=bad):
                with self.assertRaises(ValueError):
                    one_hand_layout.order_one_hand_actions([act("a", bad)], "right")

    # {"責務":{"test_zero_priority_ok":"優先度 0 は有効であることを確かめる"}}
    def test_zero_priority_ok(self):
        self.assertEqual(one_hand_layout.order_one_hand_actions([act("a", 0)], "right"), ["a"])

    # {"責務":{"test_bad_container":"操作の列が列でない・要素が辞書でないとき拒否することを確かめる"}}
    def test_bad_container(self):
        with self.assertRaises(ValueError):
            one_hand_layout.order_one_hand_actions("abc", "right")
        with self.assertRaises(ValueError):
            one_hand_layout.order_one_hand_actions(["a"], "right")

    # {"責務":{"test_single_action_both_hands":"操作が1件のとき、利き手によらず同じ名前の列になることを確かめる"}}
    def test_single_action_both_hands(self):
        self.assertEqual(one_hand_layout.order_one_hand_actions([act("only", 4)], "right"), ["only"])
        self.assertEqual(one_hand_layout.order_one_hand_actions([act("only", 4)], "left"), ["only"])

    # {"責務":{"test_tuple_input_returns_list":"操作の列としてタプルを渡せ、結果は list で返ることを確かめる"}}
    def test_tuple_input_returns_list(self):
        result = one_hand_layout.order_one_hand_actions((act("a", 1), act("b", 2)), "right")
        self.assertIsInstance(result, list)
        self.assertEqual(result, ["b", "a"])

    # {"責務":{"test_extra_keys_are_ignored":"name と priority 以外のキーは並びに影響しないことを確かめる"}}
    def test_extra_keys_are_ignored(self):
        actions = [{"name": "a", "priority": 1, "memo": "x"}, {"name": "b", "priority": 2, "memo": "y"}]
        self.assertEqual(one_hand_layout.order_one_hand_actions(actions, "right"), ["b", "a"])

    # {"責務":{"test_huge_priority_values_order":"非常に大きい整数の優先度でも正しく並ぶことを確かめる"}}
    def test_huge_priority_values_order(self):
        actions = [act("a", 10 ** 30), act("b", 2 ** 70), act("c", 5)]
        self.assertEqual(one_hand_layout.order_one_hand_actions(actions, "right"), ["a", "b", "c"])
        self.assertEqual(one_hand_layout.order_one_hand_actions(actions, "left"), ["c", "b", "a"])

    # {"責務":{"test_names_are_case_sensitive":"大文字と小文字の名前は別の操作として扱うことを確かめる"}}
    def test_names_are_case_sensitive(self):
        actions = [act("a", 1), act("A", 1)]
        self.assertEqual(one_hand_layout.order_one_hand_actions(actions, "right"), ["a", "A"])
        self.assertEqual(one_hand_layout.order_one_hand_actions(actions, "left"), ["A", "a"])

    # {"責務":{"test_bool_name_is_rejected":"名前に真偽値を渡した場合に拒否することを確かめる"}}
    def test_bool_name_is_rejected(self):
        for bad in [True, False]:
            with self.subTest(name=bad), self.assertRaises(ValueError):
                one_hand_layout.order_one_hand_actions([act(bad, 1)], "left")

    # {"責務":{"test_stable_then_left_reverses":"同順位の入力順を保ったうえで、左利きでは全体が反転することを確かめる"}}
    def test_stable_then_left_reverses(self):
        actions = [act("x", 2), act("y", 2), act("z", 7), act("w", 2)]
        self.assertEqual(one_hand_layout.order_one_hand_actions(actions, "left"), ["w", "y", "x", "z"])

    # {"責務":{"test_bad_handedness_with_empty_list":"操作が空でも利き手が不正なら拒否することを確かめる"}}
    def test_bad_handedness_with_empty_list(self):
        with self.assertRaises(ValueError):
            one_hand_layout.order_one_hand_actions([], "middle")

    # {"責務":{"test_zero_priority_sorts_last":"優先度 0 の操作は、正の優先度より後ろに並ぶことを確かめる"}}
    def test_zero_priority_sorts_last(self):
        actions = [act("a", 0), act("b", 1)]
        self.assertEqual(one_hand_layout.order_one_hand_actions(actions, "right"), ["b", "a"])

    # {"責務":{"test_non_dict_after_valid_is_rejected":"正しい要素の後に辞書でない要素があっても拒否することを確かめる"}}
    def test_non_dict_after_valid_is_rejected(self):
        with self.assertRaises(ValueError):
            one_hand_layout.order_one_hand_actions([act("a", 1), 5], "right")

    # {"責務":{"test_many_same_priority_keeps_order":"50件の同順位の操作が入力順を保ち、左では反転することを確かめる"}}
    def test_many_same_priority_keeps_order(self):
        names = [f"n{i}" for i in range(50)]
        actions = [act(n, 3) for n in names]
        self.assertEqual(one_hand_layout.order_one_hand_actions(actions, "right"), names)
        self.assertEqual(one_hand_layout.order_one_hand_actions(actions, "left"), list(reversed(names)))


if __name__ == "__main__":
    unittest.main()
