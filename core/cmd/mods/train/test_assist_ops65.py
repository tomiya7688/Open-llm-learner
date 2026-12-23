"""assist_ops65 の配信 op の登録と、入力の誤りの変換を確かめる試験です。"""

import unittest

import assist_ops65
import trainer


class AssistOps65Test(unittest.TestCase):
    # {"責務": "検査の配線 7 件の op が登録され、誤った入力が InputError になることを確かめる", "処理": "OPS の鍵の一覧と非 dict の入力を確かめる", "引数": "なし", "戻り値": "なし", "副作用": "なし", "エラー": "試験の失敗は unittest が報告する", "補足": "学習の状態には触れない"}

    def test_seven_ops_registered(self):
        # 7 個の op 名が OPS にあることを確かめる
        self.assertEqual(set(assist_ops65.OPS), {'utility_merge_base_check_op', 'utility_message_role_check_op', 'utility_mime_image_check_op', 'utility_min_length_check_op', 'utility_model_card_field_check_op', 'utility_model_card_section_check_op', 'utility_model_family_check_op'})

    def test_non_dict_input_becomes_input_error(self):
        # 辞書でない入力は利用者向けの InputError になることを確かめる
        with self.assertRaises(trainer.InputError):
            assist_ops65.OPS["utility_merge_base_check_op"]("not a dict")


if __name__ == "__main__":
    unittest.main()
