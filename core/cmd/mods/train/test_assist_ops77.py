"""assist_ops77 の配信 op の登録と、入力の誤りの変換を確かめる試験です。"""

import unittest

import assist_ops77
import trainer


class AssistOps77Test(unittest.TestCase):
    # {"責務": "検査の配線 10 件の op が登録され、誤った入力が InputError になることを確かめる", "処理": "OPS の鍵の一覧と非 dict の入力を確かめる", "引数": "なし", "戻り値": "なし", "副作用": "なし", "エラー": "試験の失敗は unittest が報告する", "補足": "学習の状態には触れない"}

    def test_ten_ops_registered(self):
        # 10 個の op 名が OPS にあることを確かめる
        self.assertEqual(set(assist_ops77.OPS), {'utility_stop_word_check_op', 'utility_stop_seq_count_check_op', 'utility_system_prompt_len_check_op', 'utility_strata_port_check_op', 'utility_storage_cap_check_op', 'utility_storage_free_check_op', 'utility_style_guide_check_op', 'utility_summary_ratio_check_op', 'utility_swap_limit_check_op', 'utility_swap_mb_check_op'})

    def test_non_dict_input_becomes_input_error(self):
        # 辞書でない入力は利用者向けの InputError になることを確かめる
        with self.assertRaises(trainer.InputError):
            assist_ops77.OPS["utility_swap_mb_check_op"]("not a dict")


if __name__ == "__main__":
    unittest.main()
