"""Issue #168 追補 (E201) の assist 操作 (assist_ops_issue_ab) の試験。

実行: cd core/cmd/mods/train && python3 -m unittest test_assist_ops_issue_ab -q
"""

import unittest

from assist_ops_issue_ab import OPS, run_rule_conflicts, run_weighted_neighbors


# {"責務":"追補の assist 操作の試験をまとめる","処理":["OPS の登録・入力検査・結果の各ケースを検証する"],"引数":{},"戻り値":"なし","エラー":"検証に失敗すると AssertionError"}
class AssistOpsIssueABTest(unittest.TestCase):
    # {"責務":"OPS に2つの操作名が登録されていることを確かめる","処理":["キーの集合を比べる","値の関数を比べる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_ops_registry_contents(self):
        self.assertEqual(set(OPS), {"utility_rule_conflicts", "utility_weighted_neighbors"})
        self.assertIs(OPS["utility_rule_conflicts"], run_rule_conflicts)
        self.assertIs(OPS["utility_weighted_neighbors"], run_weighted_neighbors)

    # {"責務":"rule_conflicts が衝突と循環の両方を返すことを確かめる","処理":["衝突と循環を含む規則を渡す","conflicts と cycles の件数を比べる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_rule_conflicts_returns_both_keys(self):
        result = run_rule_conflicts({"rules": [["a", "b"], ["a", "c"], ["b", "a"]]})
        self.assertEqual(set(result), {"conflicts", "cycles"})
        self.assertEqual([(c["i"], c["j"]) for c in result["conflicts"]], [(0, 1)])
        self.assertEqual(result["cycles"], [[0, 2]])

    # {"責務":"rule_conflicts で規則が無いとき空の結果を返すことを確かめる","処理":["空の rules を渡す","両方の値が空であることを比べる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_rule_conflicts_empty(self):
        self.assertEqual(run_rule_conflicts({"rules": []}), {"conflicts": [], "cycles": []})

    # {"責務":"weighted_neighbors が重みの dict を返すことを確かめる","処理":["距離の並びを渡す","weights の値を比べる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_weighted_neighbors_returns_weights(self):
        result = run_weighted_neighbors({"distances": [["a", 0], ["b", 1], ["a", 1]]})
        self.assertEqual(set(result), {"weights"})
        self.assertAlmostEqual(result["weights"]["a"], 1.5)
        self.assertAlmostEqual(result["weights"]["b"], 0.5)

    # {"責務":"params が dict でなければ TypeError になることを確かめる","処理":["両操作にリストを渡す","TypeError を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_params_must_be_dict(self):
        with self.assertRaises(TypeError):
            run_rule_conflicts([])
        with self.assertRaises(TypeError):
            run_weighted_neighbors(["a"])

    # {"責務":"必須キーが無いとき日本語の ValueError でキー名を示すことを確かめる","処理":["空の dict を両操作に渡す","メッセージにキー名が含まれるか確かめる"],"引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_missing_required_key_message(self):
        with self.assertRaises(ValueError) as cm:
            run_rule_conflicts({})
        self.assertIn("rules", str(cm.exception))
        with self.assertRaises(ValueError) as cm:
            run_weighted_neighbors({})
        self.assertIn("distances", str(cm.exception))

    # {"責務":"不正な距離を含む入力を操作が拒否することを確かめる","処理":["負の距離を渡す","ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_invalid_distance_rejected(self):
        with self.assertRaises(ValueError):
            run_weighted_neighbors({"distances": [["a", -2]]})


if __name__ == "__main__":
    unittest.main()
