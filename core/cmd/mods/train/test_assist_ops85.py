"""assist_ops85 の配信 op の登録と、入力の誤りの変換を確かめる試験です。"""

import unittest

import assist_ops85
import trainer


class AssistOps85Test(unittest.TestCase):
    # {"責務": "検査の配線 9 件の op が登録され、誤った入力が InputError になることを確かめる", "処理": "OPS の鍵の一覧と非 dict の入力を確かめる", "引数": "なし", "戻り値": "なし", "副作用": "なし", "エラー": "試験の失敗は unittest が報告する", "補足": "学習の状態には触れない"}

    def test_ops_registered(self):
        # 登録された鍵が想定の 9 件と一致することを確かめる
        self.assertEqual(set(assist_ops85.OPS), {"utility_url_scheme_check_op", "utility_vocab_check_op", "utility_vram_fit_check_op", "utility_vram_reserve_check_op", "utility_warmup_ratio_check_op", "utility_warmup_steps_check_op", "utility_weight_decay_check_op", "utility_window_hour_check_op", "utility_window_open_check_op"})

    def test_non_dict_input_becomes_input_error(self):
        # 非 dict の入力が InputError になることを確かめる
        with self.assertRaises(trainer.InputError):
            assist_ops85.OPS["utility_url_scheme_check_op"]("not a dict")


if __name__ == "__main__":
    unittest.main()
