"""assist_ops17 の配信 op の登録と、入力の誤りの変換を確かめる試験です。"""

import unittest

import assist_ops17
import trainer


class AssistOps17Test(unittest.TestCase):
    # {"責務": "W73〜W80 の 8 個の op が登録され、誤った入力が InputError になることを確かめる", "処理": "OPS の鍵の一覧と、非辞書の入力での挙動を検査する", "引数": {}, "戻り値": "なし", "副作用": "なし", "エラー": "失敗時は unittest の失敗", "補足": "学習の状態には触れない"}

    def test_eight_ops_registered(self):
        # 8 個の op 名が全て OPS にあることを確かめる
        expected = {
            "utility_close_brackets_suffix_op",
            "utility_code_fence_extract_op",
            "utility_code_token_split_op",
            "utility_csv_column_consistency_op",
            "utility_curriculum_order_op",
            "utility_daily_totals_op",
            "utility_document_structure_summary_op",
            "utility_child_terms_op",
        }
        self.assertEqual(set(assist_ops17.OPS), expected)

    def test_non_dict_input_becomes_input_error(self):
        # 辞書でない入力は利用者向けの InputError になることを確かめる
        with self.assertRaises(trainer.InputError):
            assist_ops17.OPS["utility_daily_totals_op"]("not a dict")


if __name__ == "__main__":
    unittest.main()
