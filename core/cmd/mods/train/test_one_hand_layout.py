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


if __name__ == "__main__":
    unittest.main()
