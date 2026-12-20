# {"責務": "第二十五陣の配信 op（assist_ops14）の登録と、誤り入力の InputError 変換を試験する", "処理": "OPS の 4 キーと、代表 op の正常系・誤り系を確かめる", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "試験の失敗は unittest が報告する", "補足": "学習の状態には触れない"}
import unittest

import assist_ops14
import trainer

EXPECTED = {
    "utility_parallel_pair_op",
    "utility_search_terms_op",
    "utility_image_filename_op",
    "utility_keep_plan_op",
}


class AssistOps14Test(unittest.TestCase):
    # {"責務": "OPS のキー集合が第二十五陣の 4 件と一致することを確かめる", "処理": "キー集合を EXPECTED と比べる", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "不一致は assert が報告する", "補足": "なし"}
    def test_keys_match_expected(self):
        self.assertEqual(set(assist_ops14.OPS), EXPECTED)

    # {"責務": "誤った型の入力が InputError になることを確かめる", "処理": "dict 以外を渡し、InputError が上がるか見る", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "不一致は assert が報告する", "補足": "なし"}
    def test_wrong_type_raises_input_error(self):
        for name in EXPECTED:
            with self.subTest(op=name):
                with self.assertRaises(trainer.InputError):
                    assist_ops14.OPS[name]("not-a-dict")

    # {"責務": "各 op が正常な入力で dict を返すことを確かめる", "処理": "parallel_pair と search_terms の最小入力で結果を見る", "引数": "なし", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "不一致は assert が報告する", "補足": "なし"}
    def test_valid_input_returns_dict(self):
        out = assist_ops14.OPS["utility_parallel_pair_op"]({"pairs": [("a", "b")]})
        self.assertIsInstance(out, dict)
        out = assist_ops14.OPS["utility_search_terms_op"]({"terms": ["a", "a"]})
        self.assertIsInstance(out, dict)


if __name__ == "__main__":
    unittest.main()
