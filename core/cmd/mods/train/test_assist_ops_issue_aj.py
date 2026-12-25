"""assist_ops_issue_aj モジュールの単体試験です。"""

import unittest

from assist_ops_issue_aj import OPS, run_method_recommend


class RunMethodRecommendTest(unittest.TestCase):
    # 正しい入力では candidates キーに候補リストを返す
    def test_returns_candidates_key(self):
        result = run_method_recommend({"purpose": "検索", "vram_mb": 0, "ram_mb": 0})
        self.assertIn("candidates", result)
        self.assertTrue(result["candidates"])

    # 候補は method・reason・fits を持つ辞書である
    def test_candidates_have_expected_fields(self):
        result = run_method_recommend({"purpose": "分類", "vram_mb": 4096, "ram_mb": 0})
        for item in result["candidates"]:
            self.assertEqual(set(item), {"method", "reason", "fits"})

    # 余分なキーは無視され、結果は変わらない
    def test_extra_keys_are_ignored(self):
        base = {"purpose": "要約", "vram_mb": 0, "ram_mb": 0}
        extra = dict(base, note="無関係")
        self.assertEqual(run_method_recommend(base), run_method_recommend(extra))

    # 辞書でない入力は TypeError になる
    def test_non_dict_params_raise_type_error(self):
        with self.assertRaises(TypeError):
            run_method_recommend(["翻訳", 0, 0])

    # 必要な項目が足りないと ValueError になり、不足項目を日本語で示す
    def test_missing_keys_raise_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            run_method_recommend({"purpose": "翻訳", "vram_mb": 0})
        self.assertIn("ram_mb", str(ctx.exception))

    # 空の辞書は ValueError になる
    def test_empty_dict_raises_value_error(self):
        with self.assertRaises(ValueError):
            run_method_recommend({})

    # 未知の目的は推薦側の ValueError がそのまま伝わる
    def test_unknown_purpose_propagates_value_error(self):
        with self.assertRaises(ValueError):
            run_method_recommend({"purpose": "未知", "vram_mb": 0, "ram_mb": 0})


class OpsTableTest(unittest.TestCase):
    # 操作名 utility_method_recommend が登録されている
    def test_operation_is_registered(self):
        self.assertIs(OPS["utility_method_recommend"], run_method_recommend)

    # 登録された操作を通して推薦を実行できる
    def test_registered_operation_runs(self):
        result = OPS["utility_method_recommend"](
            {"purpose": "チャット", "vram_mb": 1024, "ram_mb": 512}
        )
        self.assertTrue(result["candidates"])


if __name__ == "__main__":
    unittest.main()
