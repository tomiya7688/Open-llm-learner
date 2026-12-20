# {"責務": "第二十六陣の配信 op（assist_ops15）の登録と、誤り入力の InputError 変換を試験する", "処理": "OPS の 8 キーと、誤った型の入力を確かめる", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "試験の失敗は unittest が報告する", "補足": "学習の状態には触れない"}
import unittest

import assist_ops15
import trainer

EXPECTED = {
    "utility_chat_export_op",
    "utility_doc_search_op",
    "utility_dataset_split_op",
    "utility_csv_profile_op",
    "utility_bilingual_pair_op",
    "utility_dedupe_check_op",
    "utility_date_format_ja_op",
    "utility_dataset_normalize_op",
}


class AssistOps15Test(unittest.TestCase):
    # {"責務": "OPS のキー集合が第二十六陣の 8 件と一致することを確かめる", "処理": "キー集合を EXPECTED と比べる", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "不一致は assert が報告する", "補足": "なし"}
    def test_keys_match_expected(self):
        self.assertEqual(set(assist_ops15.OPS), EXPECTED)

    # {"責務": "誤った型の入力が InputError になることを確かめる", "処理": "dict 以外を渡し、InputError が上がるか見る", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "不一致は assert が報告する", "補足": "なし"}
    def test_wrong_type_raises_input_error(self):
        for name in EXPECTED:
            with self.subTest(op=name):
                with self.assertRaises(trainer.InputError):
                    assist_ops15.OPS[name]("not-a-dict")


if __name__ == "__main__":
    unittest.main()
