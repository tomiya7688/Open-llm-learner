# assist_ops_issue_v（Issue #152）の試験。OPS の登録、各 op の結果、引数の誤りの例外を確かめる。
# {"責務":{"モジュール":"assist_ops_issue_v の OPS と二つの run 関数を、正常系と誤りの両方で確かめる"},
#  "処理":["OPS の登録名を確かめる","run_combine_scores の結果と誤りを確かめる","run_gap_report の結果と誤りを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assist_ops_issue_v as ops  # noqa: E402


class OpsRegistryTest(unittest.TestCase):
    # {"責務":{"test_ops_names":"OPS に二つの op 名が登録されていることを確かめる"},"処理":["OPS のキーを比べる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_ops_names(self):
        self.assertEqual(
            sorted(ops.OPS.keys()),
            ["utility_combine_scores", "utility_gap_report"],
        )

    # {"責務":{"test_ops_point_to_runners":"OPS の値が run 関数を指していることを確かめる"},"処理":["各 op の関数を比べる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_ops_point_to_runners(self):
        self.assertIs(ops.OPS["utility_combine_scores"], ops.run_combine_scores)
        self.assertIs(ops.OPS["utility_gap_report"], ops.run_gap_report)


class RunCombineScoresTest(unittest.TestCase):
    # {"責務":{"test_combine_returns_scores_and_best":"合成結果と最高の能力が返ることを確かめる"},"処理":["二つの part を合成し、scores と best を比べる"],"引数":{},"戻り値":{},"副作用":{}}
    def test_combine_returns_scores_and_best(self):
        out = ops.run_combine_scores(
            {"parts": [{"math": 0.8}, {"code": 0.2}], "weights": [1, 1]}
        )
        self.assertAlmostEqual(out["scores"]["math"], 0.4)
        self.assertAlmostEqual(out["scores"]["code"], 0.1)
        self.assertEqual(out["best"], "math")

    # {"責務":{"test_combine_missing_key_error":"parts や weights が無いとき ValueError になることを確かめる"},"処理":["キーを一つ欠いた params で呼ぶ"],"引数":{},"戻り値":{},"副作用":{}}
    def test_combine_missing_key_error(self):
        with self.assertRaises(ValueError):
            ops.run_combine_scores({"parts": [{"a": 0.1}]})

    # {"責務":{"test_combine_not_dict_error":"params が dict でないとき TypeError になることを確かめる"},"処理":["リストを params として渡す"],"引数":{},"戻り値":{},"副作用":{}}
    def test_combine_not_dict_error(self):
        with self.assertRaises(TypeError):
            ops.run_combine_scores([1, 2])


class RunGapReportTest(unittest.TestCase):
    # {"責務":{"test_gap_report_ok_false":"不足がある場合に gaps と ok=False が返ることを確かめる"},"処理":["一能力だけ不足のある params で呼ぶ"],"引数":{},"戻り値":{},"副作用":{}}
    def test_gap_report_ok_false(self):
        out = ops.run_gap_report({"scores": {"a": 0.3}, "target": {"a": 0.5}})
        self.assertFalse(out["ok"])
        self.assertAlmostEqual(out["gaps"]["a"], 0.2)

    # {"責務":{"test_gap_report_ok_true":"全目標を満たすとき ok=True で gaps が空になることを確かめる"},"処理":["得点が目標以上の params で呼ぶ"],"引数":{},"戻り値":{},"副作用":{}}
    def test_gap_report_ok_true(self):
        out = ops.run_gap_report({"scores": {"a": 0.9}, "target": {"a": 0.5}})
        self.assertTrue(out["ok"])
        self.assertEqual(out["gaps"], {})

    # {"責務":{"test_gap_report_missing_key_error":"scores や target が無いとき ValueError になることを確かめる"},"処理":["target を欠いた params で呼ぶ"],"引数":{},"戻り値":{},"副作用":{}}
    def test_gap_report_missing_key_error(self):
        with self.assertRaises(ValueError):
            ops.run_gap_report({"scores": {"a": 0.1}})

    # {"責務":{"test_gap_report_not_dict_error":"params が dict でないとき TypeError になることを確かめる"},"処理":["文字列を params として渡す"],"引数":{},"戻り値":{},"副作用":{}}
    def test_gap_report_not_dict_error(self):
        with self.assertRaises(TypeError):
            ops.run_gap_report("scores")


if __name__ == "__main__":
    unittest.main()
