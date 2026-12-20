"""assist_ops31 の配信 op の登録と、入力の誤りの変換を確かめる試験です。"""

import unittest

import assist_ops31
import trainer


class AssistOps31Test(unittest.TestCase):
    # {"責務": "W137 から W144 の op が登録され、誤った入力が InputError になることを確かめる", "処理": "OPS の鍵の一覧と、非辞書の入力での挙動を検査する", "引数": {}, "戻り値": "なし", "副作用": "なし", "エラー": "失敗時は unittest の失敗", "補足": "学習の状態には触れない"}

    def test_eight_ops_registered(self):
        # 8 個の op 名が OPS にあることを確かめる
        self.assertEqual(set(assist_ops31.OPS), {"utility_agent_scope_check_op", "utility_agent_role_name_check_op", "utility_agent_tool_arg_count_check_op", "utility_agent_memory_key_check_op", "utility_agent_result_format_check_op", "utility_agent_done_ratio_check_op", "utility_agent_error_check_op", "utility_agent_plan_title_check_op"})

    def test_non_dict_input_becomes_input_error(self):
        # 辞書でない入力は利用者向けの InputError になることを確かめる
        with self.assertRaises(trainer.InputError):
            assist_ops31.OPS["utility_agent_scope_check_op"]("not a dict")


if __name__ == "__main__":
    unittest.main()
