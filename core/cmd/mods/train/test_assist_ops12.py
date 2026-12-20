# {"責務": "第二十三陣の配信 op（assist_ops12）の登録と、誤り入力の InputError 変換を試験する", "処理": "OPS の 8 キーと、代表 op の正常系・誤り系を確かめる", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "試験の失敗は unittest が報告する", "補足": "学習の状態には触れない"}
import unittest

import assist_ops12
import trainer

EXPECTED = {
    "utility_resource_summary_op",
    "utility_hardware_tier_op",
    "utility_preset_recommend_op",
    "utility_resource_contract_op",
    "utility_eval_overlap_op",
    "utility_data_mix_plan_op",
    "utility_lang_code_op",
    "utility_width_normalize_op",
}


class AssistOps12Test(unittest.TestCase):
    # {"責務": "登録された op 名の集合を確かめる", "処理": "OPS のキーが期待する 8 件と一致することを検査する", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "不一致は AssertionError", "補足": "なし"}
    def test_registered_names(self):
        self.assertEqual(set(assist_ops12.OPS), EXPECTED)

    # {"責務": "全角英数字が半角になることを確かめる", "処理": "width の op を正常入力で呼ぶ", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "なし", "補足": "なし"}
    def test_ok_call_returns_result(self):
        out = assist_ops12.OPS["utility_width_normalize_op"]({"text": "ＡＢＣ１２３"})
        self.assertEqual(out, {"text": "ABC123"})

    # {"責務": "誤り入力が InputError になることを確かめる", "処理": "必須キーの無い入力で op を呼び InputError を期待する", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "なし", "補足": "なし"}
    def test_bad_input_becomes_input_error(self):
        with self.assertRaises(trainer.InputError):
            assist_ops12.OPS["utility_lang_code_op"]({})


if __name__ == "__main__":
    unittest.main()
