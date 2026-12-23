"""assist_ops80 の配信 op の登録と、入力の誤りの変換を確かめる試験です。"""

import unittest

import assist_ops80
import trainer


class AssistOps80Test(unittest.TestCase):
    # {"責務": "検査の配線 8 件の op が登録され、誤った入力が InputError になることを確かめる", "処理": "OPS の鍵の一覧と非 dict の入力を確かめる", "引数": "なし", "戻り値": "なし", "副作用": "なし", "エラー": "試験の失敗は unittest が報告する", "補足": "学習の状態には触れない"}

    def test_eight_ops_registered(self):
        # 8 個の op 名が OPS にあることを確かめる
        self.assertEqual(set(assist_ops80.OPS), {'utility_theme_check_op', 'utility_thermal_limit_check_op', 'utility_threads_check_op', 'utility_threshold_check_op', 'utility_throttle_ratio_check_op', 'utility_timeout_check_op', 'utility_timeout_range_check_op', 'utility_toast_duration_check_op'})

    def test_non_dict_input_becomes_input_error(self):
        # 辞書でない入力は利用者向けの InputError になることを確かめる
        with self.assertRaises(trainer.InputError):
            assist_ops80.OPS["utility_toast_duration_check_op"]("not a dict")


if __name__ == "__main__":
    unittest.main()
