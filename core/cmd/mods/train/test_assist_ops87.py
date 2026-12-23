"""assist_ops87 の配信 op の登録と、入力の誤りの変換を確かめる試験です。"""

import unittest

import assist_ops87
import trainer


class AssistOps87Test(unittest.TestCase):
    # {"責務": "検査の新規 8 件の op が登録され、誤った入力が InputError になることを確かめる", "処理": "OPS の鍵の一覧と非 dict の入力を確かめる", "引数": "なし", "戻り値": "なし", "副作用": "なし", "エラー": "試験の失敗は unittest が報告する", "補足": "学習の状態には触れない"}

    def test_ops_registered(self):
        # 登録された鍵が想定の 8 件と一致することを確かめる
        self.assertEqual(set(assist_ops87.OPS), {"utility_subtitle_timecode_order_check_op", "utility_translation_length_ratio_check_op", "utility_image_pixel_budget_check_op", "utility_audio_duration_limit_check_op", "utility_date_range_order_check_op", "utility_sentence_count_range_check_op", "utility_csv_header_unique_check_op", "utility_md_table_column_match_check_op"})

    def test_non_dict_input_becomes_input_error(self):
        # 非 dict の入力が InputError になることを確かめる
        with self.assertRaises(trainer.InputError):
            assist_ops87.OPS["utility_csv_header_unique_check_op"]("not a dict")


if __name__ == "__main__":
    unittest.main()
