# assist_ops_issue_bc の試験（Issue #88）。正常系、引数の型違い、必須項目の欠落、rare の省略、OPS の登録を確かめる。
# {"責務":{"test_assist_ops_issue_bc":"utility_retention_check の入口を、正常系と入力の誤りの両方で確かめる"},
#  "処理":["正常な要求で結果の形を確かめる","辞書でない要求が TypeError になることを確かめる","必須項目の欠落が ValueError になることを確かめる","rare の省略と指定を確かめる","OPS に名前が登録されていることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assist_ops_issue_bc  # noqa: E402


class AssistOpsIssueBcTest(unittest.TestCase):
    # {"責務":{"test_normal_request_returns_result":"正常な要求で result に判定結果が入ることを確かめる"},
    #  "処理":["before・after・tolerance を渡して呼ぶ","result の ok と regressed を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_normal_request_returns_result(self):
        out = assist_ops_issue_bc.run_retention_check(
            {"before": {"a": 0.9}, "after": {"a": 0.5}, "tolerance": 0.1}
        )
        self.assertIn("result", out)
        self.assertFalse(out["result"]["ok"])
        self.assertEqual(out["result"]["regressed"][0]["case"], "a")

    # {"責務":{"test_rare_passed_through":"rare を指定した時に rare_regressed に反映されることを確かめる"},
    #  "処理":["rare を含む要求を呼ぶ","rare_regressed を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_rare_passed_through(self):
        out = assist_ops_issue_bc.run_retention_check(
            {"before": {"r": 0.5}, "after": {"r": 0.45}, "tolerance": 0.2, "rare": ["r"]}
        )
        self.assertEqual(out["result"]["rare_regressed"], ["r"])
        self.assertFalse(out["result"]["ok"])

    # {"責務":{"test_rare_omitted_is_ok":"rare を省略しても動き、低下が許容内なら ok になることを確かめる"},
    #  "処理":["rare を含まない要求を呼ぶ","ok が True であることを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_rare_omitted_is_ok(self):
        out = assist_ops_issue_bc.run_retention_check(
            {"before": {"a": 0.5}, "after": {"a": 0.45}, "tolerance": 0.1}
        )
        self.assertTrue(out["result"]["ok"])

    # {"責務":{"test_non_dict_raises_type_error":"params が辞書でない時は TypeError になることを確かめる"},
    #  "処理":["リストを渡して呼ぶ","TypeError を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            assist_ops_issue_bc.run_retention_check([1, 2, 3])

    # {"責務":{"test_missing_key_raises_value_error":"必須項目が無い時は ValueError になり、項目名が含まれることを確かめる"},
    #  "処理":["tolerance を抜いて呼ぶ","ValueError とメッセージの項目名を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            assist_ops_issue_bc.run_retention_check({"before": {"a": 0.5}, "after": {"a": 0.5}})
        self.assertIn("tolerance", str(ctx.exception))

    # {"責務":{"test_all_keys_missing_listed":"必須項目が全て無い時、三つの項目名がすべてメッセージに出ることを確かめる"},
    #  "処理":["空の辞書で呼ぶ","メッセージに before・after・tolerance が含まれることを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_all_keys_missing_listed(self):
        with self.assertRaises(ValueError) as ctx:
            assist_ops_issue_bc.run_retention_check({})
        message = str(ctx.exception)
        for key in ("before", "after", "tolerance"):
            self.assertIn(key, message)

    # {"責務":{"test_bad_value_raises_value_error":"スコアの値が不正な時は retention_gate の ValueError になることを確かめる"},
    #  "処理":["範囲外のスコアで呼ぶ","ValueError を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_bad_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_bc.run_retention_check(
                {"before": {"a": 2.0}, "after": {"a": 0.5}, "tolerance": 0.0}
            )

    # {"責務":{"test_ops_registered":"OPS に utility_retention_check が登録されていることを確かめる"},
    #  "処理":["OPS のキーを確かめる","対応する関数が run_retention_check であることを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":"なし","エラー":"なし"}
    def test_ops_registered(self):
        self.assertIn("utility_retention_check", assist_ops_issue_bc.OPS)
        self.assertIs(assist_ops_issue_bc.OPS["utility_retention_check"], assist_ops_issue_bc.run_retention_check)


if __name__ == "__main__":
    unittest.main()
