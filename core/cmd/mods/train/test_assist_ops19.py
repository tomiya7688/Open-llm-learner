"""assist_ops19 の配信 op の登録と、入力の誤りの変換を確かめる試験です。"""

import unittest

import assist_ops19
import trainer


class AssistOps19Test(unittest.TestCase):
    # {"責務": "W98〜W100 の 3 個の op が登録され、誤った入力が InputError になることを確かめる", "処理": "OPS の鍵の一覧と、非辞書の入力での挙動を検査する", "引数": {}, "戻り値": "なし", "副作用": "なし", "エラー": "失敗時は unittest の失敗", "補足": "学習の状態には触れない"}

    def test_three_ops_registered(self):
        # 3 個の op 名が全て OPS にあることを確かめる
        expected = {"utility_hf_token_source_op", "utility_hf_token_display_op", "utility_hf_cli_args_op"}
        self.assertEqual(set(assist_ops19.OPS), expected)

    def test_non_dict_input_becomes_input_error(self):
        # 辞書でない入力は利用者向けの InputError になることを確かめる
        with self.assertRaises(trainer.InputError):
            assist_ops19.OPS["utility_hf_token_display_op"]("not a dict")


if __name__ == "__main__":
    unittest.main()
