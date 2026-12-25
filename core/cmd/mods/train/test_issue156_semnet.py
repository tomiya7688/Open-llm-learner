"""issue156_semnet の単体試験（Issue #156）。"""

import unittest

from issue156_semnet import link_score, spread_activation, top_k, validate_net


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


class LinkScoreTest(unittest.TestCase):
    # 直接リンクがある2概念は 1.0 になることを確認する
    def test_direct_link_is_one(self):
        self.assertEqual(link_score(_net(), "猫", "動物"), 1.0)

    # リンクの向きを問わず 1.0 になることを確認する
    def test_direct_link_is_symmetric(self):
        self.assertEqual(link_score(_net(), "動物", "猫"), 1.0)

    # 直接は繋がらず共通の隣接がある2概念は 0.5 になることを確認する
    def test_shared_neighbor_is_half(self):
        self.assertEqual(link_score(_net(), "猫", "犬"), 0.5)

    # 繋がりも共通の隣接も無い2概念は 0.0 になることを確認する
    def test_unrelated_is_zero(self):
        self.assertEqual(link_score(_net(), "猫", "車"), 0.0)

    # 不正なネットワークを渡すと ValueError になることを確認する
    def test_invalid_net_raises(self):
        with self.assertRaises(ValueError):
            link_score({"concepts": ["猫"], "links": [["猫", "is-a", "動物"]]}, "猫", "動物")


class SpreadActivationTest(unittest.TestCase):
    # ステップ数 0 では起点だけが活性 1.0 になることを確認する
    def test_zero_steps_only_start(self):
        self.assertEqual(spread_activation(_net(), "猫", 0, 0.5), {"猫": 1.0})

    # 1ステップ後に隣接が decay 倍の活性を受け取ることを確認する
    def test_one_step_passes_decay(self):
        result = spread_activation(_net(), "猫", 1, 0.5)
        self.assertEqual(result, {"猫": 1.0, "動物": 0.5})

    # 2ステップで寄与が加算されることを確認する
    def test_two_steps_sum_contributions(self):
        result = spread_activation(_net(), "猫", 2, 0.5)
        self.assertAlmostEqual(result["猫"], 1.25)
        self.assertAlmostEqual(result["動物"], 1.0)
        self.assertAlmostEqual(result["犬"], 0.25)
        self.assertAlmostEqual(result["魚"], 0.25)

    # 到達しない孤立概念は活性の dict に含まれないことを確認する
    def test_unreachable_concept_absent(self):
        self.assertNotIn("車", spread_activation(_net(), "猫", 3, 0.5))

    # decay が 1.0 の時も受け付けることを確認する
    def test_decay_one_is_allowed(self):
        result = spread_activation(_net(), "猫", 1, 1.0)
        self.assertEqual(result["動物"], 1.0)

    # 存在しない起点は ValueError になることを確認する
    def test_unknown_start_raises(self):
        with self.assertRaises(ValueError):
            spread_activation(_net(), "鳥", 1, 0.5)

    # 負のステップ数は ValueError になることを確認する
    def test_negative_steps_raises(self):
        with self.assertRaises(ValueError):
            spread_activation(_net(), "猫", -1, 0.5)

    # 小数のステップ数は ValueError になることを確認する
    def test_float_steps_raises(self):
        with self.assertRaises(ValueError):
            spread_activation(_net(), "猫", 1.5, 0.5)

    # decay が 0 の時は ValueError になることを確認する
    def test_zero_decay_raises(self):
        with self.assertRaises(ValueError):
            spread_activation(_net(), "猫", 1, 0)

    # decay が 1 を超える時は ValueError になることを確認する
    def test_decay_above_one_raises(self):
        with self.assertRaises(ValueError):
            spread_activation(_net(), "猫", 1, 1.5)


class TopKTest(unittest.TestCase):
    # 活性の高い順に並ぶことを確認する
    def test_sorted_by_activation(self):
        self.assertEqual(top_k({"a": 0.2, "b": 0.9, "c": 0.5}, 2), ["b", "c"])

    # 同値の時は概念名の昇順になることを確認する
    def test_ties_sorted_by_name(self):
        self.assertEqual(top_k({"b": 0.5, "a": 0.5, "c": 1.0}, 2), ["c", "a"])

    # k が件数より大きい時は全件を返すことを確認する
    def test_k_larger_than_count(self):
        result = top_k({"a": 0.1, "b": 0.2}, 10)
        self.assertEqual(len(result), 2)

    # k が 1 の時は先頭 1 件だけになることを確認する
    def test_k_one(self):
        self.assertEqual(top_k({"x": 0.3, "y": 0.7}, 1), ["y"])

    # 空の活性からは空 list になることを確認する
    def test_empty_activation(self):
        self.assertEqual(top_k({}, 3), [])

    # k が 0 の時は ValueError になることを確認する
    def test_zero_k_raises(self):
        with self.assertRaises(ValueError):
            top_k({"a": 1.0}, 0)


class ValidateNetTest(unittest.TestCase):
    # 正しいネットワークでは問題が無いことを確認する
    def test_valid_net_has_no_problems(self):
        self.assertEqual(validate_net(_net()), [])

    # dict 以外は問題として報告されることを確認する
    def test_non_dict_reported(self):
        problems = validate_net(["猫"])
        self.assertEqual(len(problems), 1)

    # 未知の概念を指すリンクは問題として報告されることを確認する
    def test_unknown_concept_reported(self):
        net = {"concepts": ["猫"], "links": [["猫", "is-a", "鳥"]]}
        self.assertTrue(any("鳥" in problem for problem in validate_net(net)))

    # 空の関係名は問題として報告されることを確認する
    def test_empty_relation_reported(self):
        net = {"concepts": ["猫", "動物"], "links": [["猫", "", "動物"]]}
        self.assertTrue(validate_net(net))

    # 3要素でないリンクは問題として報告されることを確認する
    def test_wrong_link_length_reported(self):
        net = {"concepts": ["猫", "動物"], "links": [["猫", "動物"]]}
        self.assertTrue(validate_net(net))


if __name__ == "__main__":
    unittest.main()
