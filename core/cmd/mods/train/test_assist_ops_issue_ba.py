# 操作の一覧の検索と組み合わせの op（Issue #92）の試験。正常系、要求の型違い、項目の欠落、登録の名前を確かめる。
# {"責務":"assist_ops_issue_ba の二つの op と登録を標準ライブラリの unittest で確かめる",
#  "処理":["検索の op の結果と誤りを確かめる","組み合わせの op の結果と誤りを確かめる","OPS の登録の名前を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
import unittest

import assist_ops_issue_ba


class ActionSearchOpTest(unittest.TestCase):
    # {"責務":"utility_action_search の正常系と誤りを確かめる","処理":["text で検索し ids を確かめる","項目の欠落と型の誤りを確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_search_returns_ids(self):
        # text で一致した id が ids に入ることを確かめる
        out = assist_ops_issue_ba.run_action_search({"text": "翻訳"})
        self.assertEqual(out, {"ids": ["tr_ja_en", "tr_en_ja"]})

    def test_search_no_match_returns_empty_ids(self):
        # 一致が無い時は ids が空になることを確かめる
        out = assist_ops_issue_ba.run_action_search({"text": "存在しない語"})
        self.assertEqual(out, {"ids": []})

    def test_search_missing_text_raises_japanese_value_error(self):
        # text が無い時は日本語の ValueError になることを確かめる
        with self.assertRaises(ValueError) as ctx:
            assist_ops_issue_ba.run_action_search({})
        self.assertIn("text", str(ctx.exception))

    def test_search_non_dict_raises_type_error(self):
        # 要求が辞書でなければ TypeError になることを確かめる
        with self.assertRaises(TypeError):
            assist_ops_issue_ba.run_action_search(["翻訳"])


class ActionCombineOpTest(unittest.TestCase):
    # {"責務":"utility_action_combine の正常系と誤りを確かめる","処理":["異なる分類の組み合わせを確かめる","同じ分類と項目の欠落を確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_combine_different_categories_is_ok(self):
        # 異なる分類の組み合わせが ok になることを確かめる
        out = assist_ops_issue_ba.run_action_combine({"first": "tr_ja_en", "second": "cls_type"})
        self.assertTrue(out["result"]["ok"])
        self.assertIsInstance(out["result"]["reason"], str)

    def test_combine_same_category_is_not_ok(self):
        # 同じ分類の組み合わせが ok にならないことを確かめる
        out = assist_ops_issue_ba.run_action_combine({"first": "sum_short", "second": "sum_points"})
        self.assertFalse(out["result"]["ok"])

    def test_combine_missing_second_raises_japanese_value_error(self):
        # second が無い時は日本語の ValueError になることを確かめる
        with self.assertRaises(ValueError) as ctx:
            assist_ops_issue_ba.run_action_combine({"first": "tr_ja_en"})
        self.assertIn("second", str(ctx.exception))

    def test_combine_non_dict_raises_type_error(self):
        # 要求が辞書でなければ TypeError になることを確かめる
        with self.assertRaises(TypeError):
            assist_ops_issue_ba.run_action_combine("tr_ja_en")


class RegistrationTest(unittest.TestCase):
    # {"責務":"OPS の登録の名前を確かめる","処理":["二つの op 名が登録されていることを確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_ops_registers_both_names(self):
        # 二つの op 名と関数の対応を確かめる
        self.assertIs(assist_ops_issue_ba.OPS["utility_action_search"], assist_ops_issue_ba.run_action_search)
        self.assertIs(assist_ops_issue_ba.OPS["utility_action_combine"], assist_ops_issue_ba.run_action_combine)


if __name__ == "__main__":
    unittest.main()
