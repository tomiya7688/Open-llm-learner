# {"責務": "第十九陣の配信 op（assist_ops10）の登録と、誤り入力の InputError 変換を試験する", "処理": "OPS の 8 キーと各 op の正常系・誤り系を確かめる", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "試験の失敗は unittest が報告する", "補足": "学習の状態には触れない"}
import unittest

import assist_ops10
import trainer

EXPECTED = {
    "utility_batch_fit_op",
    "utility_grad_accum_op",
    "utility_lr_scale_op",
    "utility_ckpt_name_op",
    "utility_prompt_render_op",
    "utility_license_check_op",
    "utility_display_format_op",
    "utility_model_slug_op",
}


class AssistOps10Test(unittest.TestCase):
    # {"責務": "登録された op 名の集合を確かめる", "処理": "OPS のキーが期待する 8 件と一致することを検査する", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "不一致は AssertionError", "補足": "なし"}
    def test_registered_names(self):
        self.assertEqual(set(assist_ops10.OPS), EXPECTED)

    # {"責務": "正常な入力で結果が返ることを確かめる", "処理": "batch fit の op を正常入力で呼ぶ", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "なし", "補足": "なし"}
    def test_ok_call_returns_result(self):
        out = assist_ops10.OPS["utility_batch_fit_op"]({"free_bytes": 10**9, "bytes_per_sample": 1000})
        self.assertEqual(out, {"batch_size": 1000000})

    # {"責務": "誤り入力が InputError になることを確かめる", "処理": "必須キーが無い入力で op を呼び InputError を期待する", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "なし", "補足": "なし"}
    def test_bad_input_becomes_input_error(self):
        with self.assertRaises(trainer.InputError):
            assist_ops10.OPS["utility_batch_fit_op"]({})

    # {"責務": "型の誤りも InputError になることを確かめる", "処理": "dict でない入力で op を呼び InputError を期待する", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "なし", "補足": "なし"}
    def test_non_dict_becomes_input_error(self):
        with self.assertRaises(trainer.InputError):
            assist_ops10.OPS["utility_batch_fit_op"]("not a dict")


if __name__ == "__main__":
    unittest.main()
