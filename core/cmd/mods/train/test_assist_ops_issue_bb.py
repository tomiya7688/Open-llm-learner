# assist_ops_issue_bb の試験（Issue #48）。標準ライブラリの unittest だけを使う。
import unittest

import assist_ops_issue_bb


# {"責務":"評価値の集約の op（utility_score_aggregate）の入口を確かめる試験","処理":["op の登録と結果の形を確かめる","欠損の既定値・各モードを確かめる","型と必須項目の誤りを確かめる"],"引数":{},"戻り値":"なし（unittest の結果）","副作用":"なし","エラー":"振る舞いが違う時は試験が失敗する"}
class AssistOpsIssueBbTest(unittest.TestCase):
    # op 名が集約の関数に対応している
    def test_ops_registered(self):
        self.assertIs(assist_ops_issue_bb.OPS["utility_score_aggregate"], assist_ops_issue_bb.run_score_aggregate)

    # 正常な要求は result の辞書で返る
    def test_returns_result_dict(self):
        out = assist_ops_issue_bb.run_score_aggregate(
            {"scores": {"a": 1.0, "b": 0.0}, "weights": {"a": 3, "b": 1}}
        )
        self.assertIn("result", out)
        self.assertAlmostEqual(out["result"]["score"], 0.75)
        self.assertEqual(out["result"]["used"], 2)

    # missing を省略すると skip として扱われる
    def test_missing_defaults_to_skip(self):
        out = assist_ops_issue_bb.run_score_aggregate(
            {"scores": {"a": None, "b": 0.6}, "weights": {"a": 1, "b": 1}}
        )
        self.assertAlmostEqual(out["result"]["score"], 0.6)
        self.assertEqual(out["result"]["missing"], ["a"])

    # missing に zero を渡すと欠損を 0 として数える
    def test_missing_zero_mode(self):
        out = assist_ops_issue_bb.run_score_aggregate(
            {"scores": {"a": 1.0, "b": None}, "weights": {"a": 1, "b": 1}, "missing": "zero"}
        )
        self.assertAlmostEqual(out["result"]["score"], 0.5)

    # missing に error を渡し欠損があると、集約の ValueError がそのまま出る
    def test_missing_error_mode_propagates(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_bb.run_score_aggregate(
                {"scores": {"a": None}, "weights": {"a": 1}, "missing": "error"}
            )

    # params が辞書でなければ TypeError
    def test_non_dict_params_type_error(self):
        with self.assertRaises(TypeError):
            assist_ops_issue_bb.run_score_aggregate([1, 2])
        with self.assertRaises(TypeError):
            assist_ops_issue_bb.run_score_aggregate(None)

    # scores や weights が無いと日本語の ValueError
    def test_missing_required_keys_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            assist_ops_issue_bb.run_score_aggregate({"weights": {"a": 1}})
        self.assertIn("scores が必要です", str(ctx.exception))
        with self.assertRaises(ValueError) as ctx:
            assist_ops_issue_bb.run_score_aggregate({"scores": {"a": 0.5}})
        self.assertIn("weights が必要です", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
