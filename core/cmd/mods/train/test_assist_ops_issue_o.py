"""assist_ops_issue_o の単体試験。"""

import unittest

from assist_ops_issue_o import OPS, run_forgetting, run_paired_win


# {"責務":"assist_ops_issue_o の操作入口に対する単体試験をまとめる","処理":["操作表の登録内容を確認する","正常系の結果形式と、異常系（型・キー欠落）の例外を検証する"],"引数":{},"戻り値":"なし（unittest.TestCase の派生クラス）","エラー":"検証に失敗した時は unittest の失敗として報告される"}
class AssistOpsIssueOTest(unittest.TestCase):
    # {"責務":"操作表に2つの utility 操作が登録されていることを確認する","処理":["OPS のキー一覧を取得する","期待する2つの名前が含まれることと、対応する関数を検証する"],"引数":{},"戻り値":"なし","エラー":"登録が一致しない時は失敗する"}
    def test_ops_registry(self):
        self.assertEqual(set(OPS), {"utility_paired_win", "utility_forgetting"})
        self.assertIs(OPS["utility_paired_win"], run_paired_win)
        self.assertIs(OPS["utility_forgetting"], run_forgetting)

    # {"責務":"run_paired_win が勝率を result キーで返すことを確認する","処理":["a_scores と b_scores を与える","result の中身と形式を検証する"],"引数":{},"戻り値":"なし","エラー":"値が一致しない時は失敗する"}
    def test_run_paired_win_result(self):
        out = run_paired_win({"a_scores": [2, 0], "b_scores": [1, 1]})
        self.assertEqual(out, {"result": {"wins_a": 1, "wins_b": 1, "ties": 0, "rate_a": 0.5}})

    # {"責務":"run_forgetting が忘却量を forgetting キーで返すことを確認する","処理":["before と after を与える","forgetting の値を検証する"],"引数":{},"戻り値":"なし","エラー":"値が一致しない時は失敗する"}
    def test_run_forgetting_result(self):
        out = run_forgetting({"before": [0.9], "after": [0.6]})
        self.assertEqual(out, {"forgetting": 0.3})

    # {"責務":"params が dict でない時に TypeError になることを確認する","処理":["リストを params として両操作に与える","TypeError が送出されることを検証する"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ失敗する"}
    def test_params_not_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            run_paired_win([1, 2])
        with self.assertRaises(TypeError):
            run_forgetting("before")

    # {"責務":"必須キーが欠けた時に日本語の ValueError になることを確認する","処理":["b_scores を欠いた入力と after を欠いた入力を与える","ValueError と日本語のメッセージを検証する"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ失敗する"}
    def test_missing_keys_raise_value_error(self):
        with self.assertRaisesRegex(ValueError, "必須キーがありません"):
            run_paired_win({"a_scores": [1]})
        with self.assertRaisesRegex(ValueError, "after"):
            run_forgetting({"before": [0.5]})

    # {"責務":"値が不正な時に指標側の ValueError が伝わることを確認する","処理":["長さの違う列を与える","ValueError が送出されることを検証する"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ失敗する"}
    def test_invalid_values_propagate_value_error(self):
        with self.assertRaises(ValueError):
            run_forgetting({"before": [0.5, 0.5], "after": [0.5]})


if __name__ == "__main__":
    unittest.main()
