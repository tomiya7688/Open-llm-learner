"""assist_ops86 の配信 op の登録と、入力の誤りの変換を確かめる試験です。"""

import unittest

import assist_ops86
import trainer


class AssistOps86Test(unittest.TestCase):
    # {"責務": "検査の配線 6 件の op が登録され、誤った入力が InputError になることを確かめる", "処理": "OPS の鍵の一覧と非 dict の入力を確かめる", "引数": "なし", "戻り値": "なし", "副作用": "なし", "エラー": "試験の失敗は unittest が報告する", "補足": "学習の状態には触れない"}

    def test_ops_registered(self):
        # 登録された鍵が想定の 6 件と一致することを確かめる
        self.assertEqual(set(assist_ops86.OPS), {"utility_window_range_check_op", "utility_window_wrap_check_op", "utility_yaml_key_check_op", "utility_zip_entry_check_op", "utility_zip_name_check_op", "utility_zoom_range_check_op"})

    def test_non_dict_input_becomes_input_error(self):
        # 非 dict の入力が InputError になることを確かめる
        with self.assertRaises(trainer.InputError):
            assist_ops86.OPS["utility_zoom_range_check_op"]("not a dict")


if __name__ == "__main__":
    unittest.main()
