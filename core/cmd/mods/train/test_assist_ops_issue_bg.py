# 利用の傾向の集計の op（assist_ops_issue_bg）の試験（Issue #85）。
import unittest

import assist_ops_issue_bg


class TestAssistOpsIssueBg(unittest.TestCase):
    # OPS に utility_usage_profile が登録され、run_usage_profile を指すことを確かめる
    def test_ops_registers_usage_profile(self):
        self.assertIs(assist_ops_issue_bg.OPS["utility_usage_profile"], assist_ops_issue_bg.run_usage_profile)

    # top を省略した時は既定値 3 で集計し、{"profile": ...} を返す
    def test_default_top_and_result_shape(self):
        params = {"records": [{"use": "a", "count": 4}, {"use": "b", "count": 1}, {"use": "c", "count": 2}, {"use": "d", "count": 3}]}
        result = assist_ops_issue_bg.run_usage_profile(params)
        self.assertEqual(set(result.keys()), {"profile"})
        self.assertEqual(result["profile"]["total"], 10)
        self.assertEqual(result["profile"]["top"], ["a", "d", "c"])

    # top を指定した時はその件数で返す
    def test_explicit_top(self):
        params = {"records": [{"use": "a", "count": 4}, {"use": "b", "count": 1}], "top": 1}
        result = assist_ops_issue_bg.run_usage_profile(params)
        self.assertEqual(result["profile"]["top"], ["a"])

    # 要求が辞書でない時は TypeError
    def test_params_not_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            assist_ops_issue_bg.run_usage_profile([{"use": "a", "count": 1}])

    # records の項目が無い時は ValueError（日本語の文言）
    def test_missing_records_raises_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            assist_ops_issue_bg.run_usage_profile({"top": 2})
        self.assertIn("records", str(ctx.exception))

    # top が不正な時は usage_profile の ValueError がそのまま出る
    def test_invalid_top_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_bg.run_usage_profile({"records": [], "top": 0})

    # records の形が不正な時は ValueError
    def test_invalid_records_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_bg.run_usage_profile({"records": [{"use": "a", "count": -2}]})

    # 空の records は合計 0 の結果を返す
    def test_empty_records(self):
        result = assist_ops_issue_bg.run_usage_profile({"records": []})
        self.assertEqual(result["profile"], {"total": 0, "counts": {}, "shares": {}, "top": []})


if __name__ == "__main__":
    unittest.main()
