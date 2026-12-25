"""assist_ops_issue_e の試験（Issue #145）。標準ライブラリの unittest のみを使う。"""

import unittest

from assist_ops_issue_e import OPS, run_contamination, run_dedupe


# {"責務":"assist_ops_issue_e の操作表と実行関数を試験する","処理":["操作名の登録、汚染検出、重複除去の正常系と異常系を確かめる"],"引数":{},"戻り値":"なし","エラー":"試験の失敗は unittest が報告する"}
class AssistOpsIssueETest(unittest.TestCase):

    # {"責務":"操作表に2つの操作名が登録されていることを確かめる","処理":["OPS のキーを集める","期待の集合と比べる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_ops_registers_both_operations(self):
        self.assertEqual(set(OPS), {"utility_contamination", "utility_dedupe"})

    # {"責務":"操作表の関数が対応する実行関数と同じであることを確かめる","処理":["OPS の値を調べる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_ops_maps_to_run_functions(self):
        self.assertIs(OPS["utility_contamination"], run_contamination)
        self.assertIs(OPS["utility_dedupe"], run_dedupe)

    # {"責務":"n を省略した汚染検出が既定値8で ratio を返すことを確かめる","処理":["同一の8文字以上の文を渡す","ratio が1.0になるか確かめる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_run_contamination_default_n(self):
        result = run_contamination({"train": ["abcdefgh"], "eval": ["abcdefgh"]})
        self.assertEqual(result, {"ratio": 1.0})

    # {"責務":"n を指定した汚染検出が重ならない例で0.0を返すことを確かめる","処理":["n=4 で重ならない文を渡す","ratio が0.0になるか確かめる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_run_contamination_with_n(self):
        result = run_contamination({"train": ["abcdefgh"], "eval": ["xyzwxyzw"], "n": 4})
        self.assertEqual(result, {"ratio": 0.0})

    # {"責務":"汚染検出で eval が無い時に ValueError を返すことを確かめる","処理":["eval を除いた params で呼ぶ"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_run_contamination_missing_eval(self):
        with self.assertRaises(ValueError):
            run_contamination({"train": ["abc"]})

    # {"責務":"汚染検出で params が dict でない時に TypeError を返すことを確かめる","処理":["list を params として渡す"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_run_contamination_params_not_dict(self):
        with self.assertRaises(TypeError):
            run_contamination(["train", "eval"])

    # {"責務":"重複除去が texts と duplicates を返すことを確かめる","処理":["重複を含む list を渡す","除去後の list と重複件数を期待する"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_run_dedupe_returns_texts_and_duplicates(self):
        result = run_dedupe({"texts": ["a", "b", "a "]})
        self.assertEqual(result, {"texts": ["a", "b"], "duplicates": 1})

    # {"責務":"重複除去で texts が無い時に ValueError を返すことを確かめる","処理":["空の params で呼ぶ"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_run_dedupe_missing_texts(self):
        with self.assertRaises(ValueError):
            run_dedupe({})

    # {"責務":"重複除去で params が dict でない時に TypeError を返すことを確かめる","処理":["文字列を params として渡す"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_run_dedupe_params_not_dict(self):
        with self.assertRaises(TypeError):
            run_dedupe("texts")


if __name__ == "__main__":
    unittest.main()
