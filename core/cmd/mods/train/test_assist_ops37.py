"""assist_ops37 の配信 op の登録と、入力の誤りの変換を確かめる試験です。"""

import unittest

import assist_ops37
import trainer


class AssistOps37Test(unittest.TestCase):
    # {"責務": "W185 から W192 の op が登録され、誤った入力が InputError になることを確かめる", "処理": "OPS の鍵の一覧と、非辞書の入力での挙動を検査する", "引数": {}, "戻り値": "なし", "副作用": "なし", "エラー": "失敗時は unittest の失敗", "補足": "学習の状態には触れない"}

    def test_eight_ops_registered(self):
        # 8 個の op 名が OPS にあることを確かめる
        self.assertEqual(set(assist_ops37.OPS), {"utility_chat_code_block_lang_check_op", "utility_chat_code_fence_check_op", "utility_chat_context_fill_check_op", "utility_chat_context_used_check_op", "utility_chat_copy_format_check_op", "utility_chat_edit_check_op", "utility_chat_edit_state_check_op", "utility_chat_empty_input_check_op"})

    def test_non_dict_input_becomes_input_error(self):
        # 辞書でない入力は利用者向けの InputError になることを確かめる
        with self.assertRaises(trainer.InputError):
            assist_ops37.OPS["utility_chat_code_block_lang_check_op"]("not a dict")


if __name__ == "__main__":
    unittest.main()
