# {"責務": "第二十二陣の配信 op（assist_ops11）の登録と、誤り入力の InputError 変換を試験する", "処理": "OPS の 8 キーと、代表 op の正常系・誤り系を確かめる", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "試験の失敗は unittest が報告する", "補足": "学習の状態には触れない"}
import unittest

import assist_ops11
import trainer

EXPECTED = {
    "utility_eta_op",
    "utility_loss_summary_op",
    "utility_output_name_op",
    "utility_line_filter_op",
    "utility_eval_split_op",
    "utility_inference_stop_op",
    "utility_storage_plan_op",
    "utility_run_compare_op",
}


class AssistOps11Test(unittest.TestCase):
    # {"責務": "登録された op 名の集合を確かめる", "処理": "OPS のキーが期待する 8 件と一致することを検査する", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "不一致は AssertionError", "補足": "なし"}
    def test_registered_names(self):
        self.assertEqual(set(assist_ops11.OPS), EXPECTED)

    # {"責務": "正常な入力で結果が返ることを確かめる", "処理": "eta の op を正常入力で呼ぶ", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "なし", "補足": "なし"}
    def test_ok_call_returns_result(self):
        out = assist_ops11.OPS["utility_eta_op"]({"done_steps": 1, "total_steps": 4, "elapsed_s": 10.0})
        self.assertIn("eta_seconds", out)

    # {"責務": "誤り入力が InputError になることを確かめる", "処理": "必須キーの無い入力で op を呼び InputError を期待する", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "なし", "補足": "なし"}
    def test_bad_input_becomes_input_error(self):
        with self.assertRaises(trainer.InputError):
            assist_ops11.OPS["utility_inference_stop_op"]({})


if __name__ == "__main__":
    unittest.main()
