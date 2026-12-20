"""assist_ops28 の配信 op の登録と、入力の誤りの変換を確かめる試験です。"""

import unittest

import assist_ops28
import trainer


class AssistOps25Test(unittest.TestCase):
    # {"責務": "W88 の op が登録され、誤った入力が InputError になることを確かめる", "処理": "OPS の鍵の一覧と、非辞書の入力での挙動を検査する", "引数": {}, "戻り値": "なし", "副作用": "なし", "エラー": "失敗時は unittest の失敗", "補足": "学習の状態には触れない"}

    def test_one_op_registered(self):
        # 8 個の op 名が OPS にあることを確かめる
        self.assertEqual(set(assist_ops28.OPS), {"utility_context_fit_check_op", "utility_eval_regress_check_op", "utility_chat_image_steps_check_op", "utility_chat_image_resolution_check_op", "utility_dataset_format_check_op", "utility_vocab_size_check_op", "utility_train_eval_every_check_op", "utility_agent_step_limit_check_op"})

    def test_non_dict_input_becomes_input_error(self):
        # 辞書でない入力は利用者向けの InputError になることを確かめる
        with self.assertRaises(trainer.InputError):
            assist_ops28.OPS["utility_context_fit_check_op"]("not a dict")


if __name__ == "__main__":
    unittest.main()
