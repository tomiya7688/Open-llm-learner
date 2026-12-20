"""assist_ops39 の配信 op の登録と、入力の誤りの変換を確かめる試験です。"""

import unittest

import assist_ops39
import trainer


class AssistOps39Test(unittest.TestCase):
    # {"責務": "W201 から W208 の op が登録され、誤った入力が InputError になることを確かめる", "処理": "OPS の鍵の一覧と、非辞書の入力での挙動を検査する", "引数": {}, "戻り値": "なし", "副作用": "なし", "エラー": "失敗時は unittest の失敗", "補足": "学習の状態には触れない"}

    def test_eight_ops_registered(self):
        # 8 個の op 名が OPS にあることを確かめる
        self.assertEqual(set(assist_ops39.OPS), {"utility_chat_keep_alive_check_op", "utility_chat_keyboard_shortcut_check_op", "utility_chat_language_code_check_op", "utility_chat_markdown_heading_check_op", "utility_chat_max_tokens_check_op", "utility_chat_message_id_check_op", "utility_chat_message_len_check_op", "utility_chat_mic_state_check_op"})

    def test_non_dict_input_becomes_input_error(self):
        # 辞書でない入力は利用者向けの InputError になることを確かめる
        with self.assertRaises(trainer.InputError):
            assist_ops39.OPS["utility_chat_keep_alive_check_op"]("not a dict")


if __name__ == "__main__":
    unittest.main()
