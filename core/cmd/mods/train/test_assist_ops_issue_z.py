#!/usr/bin/env python3
# assist_ops_issue_z の試験。配信 op の登録・正常系・型の誤り・項目の欠落を確かめる。ファイル入出力は行わない。
# {"責務":{"TestAssistOpsIssueZ":"Issue #165 の配信 op を unittest で確かめる"},"処理":["OPS の登録を確かめる","run_grid と run_combo_top の正常系を確かめる","型と項目の誤りを確かめる"],"引数":{},"戻り値":{},"副作用":{"なし":"入出力を行わない"}}

import unittest

from assist_ops_issue_z import OPS, run_combo_top, run_grid


# {"責務":{"TestAssistOpsIssueZ":"assist_ops_issue_z の配信 op の振る舞いを試験するテストケースの集まり"},"処理":["登録名・結果の形・誤りの種類を確かめる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
class TestAssistOpsIssueZ(unittest.TestCase):

    # {"責務":{"test_ops_registered_names":"OPS に二つの op 名が登録されていることを確かめる"},"処理":["キーの集合を比べる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_ops_registered_names(self):
        self.assertEqual(set(OPS), {"utility_grid", "utility_combo_top"})
        self.assertIs(OPS["utility_grid"], run_grid)
        self.assertIs(OPS["utility_combo_top"], run_combo_top)

    # {"責務":{"test_run_grid_returns_configs_and_count":"run_grid が組み合わせと件数を返すことを確かめる"},"処理":["二つの選択肢で件数と先頭の組み合わせを比べる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_run_grid_returns_configs_and_count(self):
        got = run_grid({"options": {"a": [1, 2], "b": ["x"]}})
        self.assertEqual(got["count"], 2)
        self.assertEqual(got["configs"][0], {"a": 1, "b": "x"})

    # {"責務":{"test_run_combo_top_returns_top":"run_combo_top が上位の結果を top として返すことを確かめる"},"処理":["三件から上位一件を選び、件数を比べる"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_run_combo_top_returns_top(self):
        params = {
            "results": [
                {"config": {"a": 1}, "score": 0.2},
                {"config": {"a": 2}, "score": 0.8},
                {"config": {"a": 3}, "score": 0.5},
            ],
            "k": 1,
            "direction": "max",
        }
        got = run_combo_top(params)
        self.assertEqual(len(got["top"]), 1)
        self.assertEqual(got["top"][0]["config"], {"a": 2})

    # {"責務":{"test_run_grid_rejects_non_dict":"run_grid が辞書でない入力を TypeError で拒否することを確かめる"},"処理":["リストを渡す"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_run_grid_rejects_non_dict(self):
        with self.assertRaises(TypeError):
            run_grid(["options"])

    # {"責務":{"test_run_combo_top_rejects_non_dict":"run_combo_top が辞書でない入力を TypeError で拒否することを確かめる"},"処理":["文字列を渡す"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_run_combo_top_rejects_non_dict(self):
        with self.assertRaises(TypeError):
            run_combo_top("results")

    # {"責務":{"test_run_grid_missing_options":"options が無い時に日本語の ValueError を出すことを確かめる"},"処理":["空の辞書を渡す"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_run_grid_missing_options(self):
        with self.assertRaisesRegex(ValueError, "options"):
            run_grid({})

    # {"責務":{"test_run_combo_top_missing_keys":"results・k・direction のどれかが無い時に ValueError を出すことを確かめる"},"処理":["一つずつ項目を抜いた入力を渡す"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_run_combo_top_missing_keys(self):
        full = {"results": [], "k": 1, "direction": "max"}
        for key in ("results", "k", "direction"):
            params = dict(full)
            del params[key]
            with self.assertRaisesRegex(ValueError, key):
                run_combo_top(params)

    # {"責務":{"test_run_combo_top_invalid_direction":"不正な方向を渡すと ValueError になることを確かめる"},"処理":["方向 sideways を渡す"],"引数":{},"戻り値":{},"副作用":{},"エラー":{},"補足":[]}
    def test_run_combo_top_invalid_direction(self):
        with self.assertRaises(ValueError):
            run_combo_top({"results": [], "k": 1, "direction": "sideways"})


if __name__ == "__main__":
    unittest.main()
