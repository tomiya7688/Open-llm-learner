"""assist_ops_issue_bf の配信 op の登録と入力の誤りの扱いを確かめる試験です。"""

import unittest

import assist_ops_issue_bf as ops


class AssistOpsIssueBfTest(unittest.TestCase):
    # {"責務":"能力照合の配信 op が登録され、入力の誤りが正しく扱われることを確かめる","処理":["OPS の鍵を検査する","正常な入力で best を返すことを検査する","誤った入力で TypeError と ValueError になることを検査する"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"失敗時は unittest の失敗","補足":"学習の状態には触れない"}

    def test_op_registered(self):
        # 能力照合の op 名だけが OPS にあることを確かめる
        self.assertEqual(set(ops.OPS), {"utility_capability_match"})

    def test_returns_best_models(self):
        # 要求を満たすモデルの名前が合計の多い順に返ることを確かめる
        params = {
            "records": [
                {"model": "a", "capabilities": {"翻訳": 2}},
                {"model": "b", "capabilities": {"翻訳": 4, "要約": 1}},
                {"model": "c", "capabilities": {"要約": 5}},
            ],
            "required": {"翻訳": 2},
        }
        self.assertEqual(ops.OPS["utility_capability_match"](params), {"best": ["b", "a"]})

    def test_empty_records_gives_empty_best(self):
        # 宣言が空なら best が空の一覧になることを確かめる
        result = ops.run_capability_match({"records": [], "required": {}})
        self.assertEqual(result, {"best": []})

    def test_non_dict_params_is_type_error(self):
        # 入力が辞書でなければ TypeError になることを確かめる
        with self.assertRaises(TypeError):
            ops.run_capability_match(["records"])

    def test_missing_records_key_is_value_error(self):
        # records の鍵がなければ ValueError になることを確かめる
        with self.assertRaises(ValueError):
            ops.run_capability_match({"required": {}})

    def test_missing_required_key_is_value_error(self):
        # required の鍵がなければ ValueError になることを確かめる
        with self.assertRaises(ValueError):
            ops.run_capability_match({"records": []})

    def test_bad_record_is_value_error(self):
        # 宣言に capabilities がなければ ValueError になることを確かめる
        with self.assertRaises(ValueError):
            ops.run_capability_match({"records": [{"model": "a"}], "required": {}})

    def test_unknown_capability_in_record_is_value_error(self):
        # 一覧にない能力の名前が宣言にあれば ValueError になることを確かめる
        params = {"records": [{"model": "a", "capabilities": {"未知": 1}}], "required": {}}
        with self.assertRaises(ValueError):
            ops.run_capability_match(params)


if __name__ == "__main__":
    unittest.main()
