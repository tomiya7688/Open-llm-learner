# {"責務": "第二十四陣の配信 op（assist_ops13）の登録と、誤り入力の InputError 変換を試験する", "処理": "OPS の 8 キーと、代表 op の正常系・誤り系を確かめる", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "試験の失敗は unittest が報告する", "補足": "学習の状態には触れない"}
import unittest

import assist_ops13
import trainer

EXPECTED = {
    "utility_corpus_dedupe_op",
    "utility_markdown_check_op",
    "utility_bad_text_repair_op",
    "utility_check_report_op",
    "utility_rule_table_sort_op",
    "utility_storage_warning_op",
    "utility_checkpoint_list_op",
    "utility_checkpoint_budget_op",
}


class AssistOps13Test(unittest.TestCase):
    # {"責務": "登録された op 名の集合を確かめる", "処理": "OPS のキーが期待する 8 件と一致することを検査する", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "不一致は AssertionError", "補足": "なし"}
    def test_registered_names(self):
        self.assertEqual(set(assist_ops13.OPS), EXPECTED)

    # {"責務": "正常な入力で結果が返ることを確かめる", "処理": "corpus_dedupe の op を正常入力で呼ぶ", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "なし", "補足": "なし"}
    def test_ok_call_returns_result(self):
        out = assist_ops13.OPS["utility_corpus_dedupe_op"]({"lines": ["a", "a", "b"]})
        self.assertIn("result", out)

    # {"責務": "誤り入力が InputError になることを確かめる", "処理": "必須キーの無い入力で op を呼び InputError を期待する", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "なし", "補足": "なし"}
    def test_bad_input_becomes_input_error(self):
        with self.assertRaises(trainer.InputError):
            assist_ops13.OPS["utility_storage_warning_op"]({})


if __name__ == "__main__":
    unittest.main()
