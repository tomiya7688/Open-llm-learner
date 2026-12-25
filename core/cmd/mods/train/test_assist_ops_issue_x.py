"""assist_ops_issue_x の単体試験（Issue #156）。"""

import unittest

from assist_ops_issue_x import OPS, run_semnet_spread, run_semnet_top
from issue156_semnet import spread_activation, top_k


# 試験用の小さなネットワーク。猫・犬・魚は動物に繋がり、車は孤立している。
def _net():
    return {
        "concepts": ["猫", "動物", "犬", "魚", "車"],
        "links": [
            ["猫", "is-a", "動物"],
            ["犬", "is-a", "動物"],
            ["魚", "is-a", "動物"],
        ],
    }


class OpsTableTest(unittest.TestCase):
    # 操作表に2つの操作名が登録されていることを確認する
    def test_ops_keys(self):
        self.assertEqual(set(OPS), {"utility_semnet_spread", "utility_semnet_top"})

    # 操作表の関数が想定の関数を指すことを確認する
    def test_ops_point_to_runners(self):
        self.assertIs(OPS["utility_semnet_spread"], run_semnet_spread)
        self.assertIs(OPS["utility_semnet_top"], run_semnet_top)


class RunSemnetSpreadTest(unittest.TestCase):
    # 結果が spread_activation の値と一致し activation キーに入ることを確認する
    def test_matches_spread_activation(self):
        params = {"net": _net(), "start": "猫", "steps": 2, "decay": 0.5}
        result = run_semnet_spread(params)
        self.assertEqual(result, {"activation": spread_activation(_net(), "猫", 2, 0.5)})

    # params が dict でない時は TypeError になることを確認する
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            run_semnet_spread(["猫"])

    # 必要なキーが欠けている時は日本語の ValueError になることを確認する
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError) as context:
            run_semnet_spread({"net": _net(), "start": "猫", "steps": 1})
        self.assertIn("decay", str(context.exception))


class RunSemnetTopTest(unittest.TestCase):
    # 結果が top_k の上位件数と一致し top キーに入ることを確認する
    def test_matches_top_k(self):
        params = {"net": _net(), "start": "猫", "steps": 2, "decay": 0.5, "k": 2}
        expected = top_k(spread_activation(_net(), "猫", 2, 0.5), 2)
        self.assertEqual(run_semnet_top(params), {"top": expected})

    # k が欠けている時は ValueError になり、欠落キー名が含まれることを確認する
    def test_missing_k_raises_value_error(self):
        with self.assertRaises(ValueError) as context:
            run_semnet_top({"net": _net(), "start": "猫", "steps": 1, "decay": 0.5})
        self.assertIn("k", str(context.exception))

    # params が dict でない時は TypeError になることを確認する
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            run_semnet_top("猫")

    # 存在しない起点は内部の ValueError がそのまま伝わることを確認する
    def test_unknown_start_propagates(self):
        params = {"net": _net(), "start": "鳥", "steps": 1, "decay": 0.5, "k": 1}
        with self.assertRaises(ValueError):
            run_semnet_top(params)


if __name__ == "__main__":
    unittest.main()
