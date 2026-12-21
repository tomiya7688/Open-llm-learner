"""assist_ops46 の配信 op の登録と、入力の誤りの変換を確かめる試験です。"""

import unittest

import assist_ops46
import trainer


class AssistOps46Test(unittest.TestCase):
    # {"責務": "W257 から W264 の op が登録され、誤った入力が InputError になることを確かめる", "処理": "OPS の鍵の一覧と非 dict の入力を確かめる", "引数": "なし", "戻り値": "なし", "副作用": "なし", "エラー": "試験の失敗は unittest が報告する", "補足": "学習の状態には触れない"}

    def test_eight_ops_registered(self):
        # 8 個の op 名が OPS にあることを確かめる
        self.assertEqual(set(assist_ops46.OPS), {"utility_cli_flag_check_op", "utility_cmd_check_op", "utility_concurrency_check_op", "utility_context_budget_check_op", "utility_context_len_check_op", "utility_contrast_ratio_check_op", "utility_cooldown_check_op", "utility_copy_ok_check_op"})

    def test_non_dict_input_becomes_input_error(self):
        # 辞書でない入力は利用者向けの InputError になることを確かめる
        with self.assertRaises(trainer.InputError):
            assist_ops46.OPS["utility_cmd_check_op"]("not a dict")


if __name__ == "__main__":
    unittest.main()
