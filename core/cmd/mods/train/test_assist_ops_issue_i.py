"""assist_ops_issue_i の試験。補助操作の辞書、引数検査、実行結果の包み方を確かめる。"""

import unittest

from assist_ops_issue_i import OPS, run_delta_update, run_selective_scan


# {"責務":"Issue #139 補助操作の登録と引数検査をまとめて試験する","処理":["OPS の登録内容を確かめる","選択的スキャンの結果と異常系を確かめる","デルタ則更新の結果と異常系を確かめる"],"引数":{},"戻り値":"なし","エラー":"なし"}
class AssistOpsIssueITest(unittest.TestCase):

    # {"責務":"OPS に二つの操作名だけが登録されていることを確かめる","処理":["キーの集合を期待値と比べる"],"引数":{},"戻り値":"なし","エラー":"なし"}
    def test_ops_registers_exactly_two_operations(self):
        self.assertEqual(set(OPS), {"utility_selective_scan", "utility_delta_update"})

    # {"責務":"OPS の値が対応する実行関数であることを確かめる","処理":["各操作名の値を実行関数と比べる"],"引数":{},"戻り値":"なし","エラー":"なし"}
    def test_ops_maps_to_run_functions(self):
        self.assertIs(OPS["utility_selective_scan"], run_selective_scan)
        self.assertIs(OPS["utility_delta_update"], run_delta_update)

    # {"責務":"選択的スキャン補助操作が states で結果を包むことを確かめる","処理":["小さな系列を渡して states の値を確かめる"],"引数":{},"戻り値":"なし","エラー":"なし"}
    def test_run_selective_scan_returns_states(self):
        result = run_selective_scan({"xs": [1, 2], "decays": [0.5, 0.5], "inputs": [1, 1]})
        self.assertEqual(result, {"states": [1.0, 2.5]})

    # {"責務":"選択的スキャン補助操作が dict 以外を拒否することを確かめる","処理":["list を渡して TypeError を確かめる"],"引数":{},"戻り値":"なし","エラー":"TypeError を期待"}
    def test_run_selective_scan_rejects_non_dict(self):
        with self.assertRaises(TypeError):
            run_selective_scan([1, 2, 3])

    # {"責務":"選択的スキャン補助操作が必要キーの不足を拒否することを確かめる","処理":["decays を欠いた dict で ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"ValueError を期待"}
    def test_run_selective_scan_rejects_missing_key(self):
        with self.assertRaises(ValueError):
            run_selective_scan({"xs": [1], "inputs": [1]})

    # {"責務":"デルタ則補助操作が state で結果を包むことを確かめる","処理":["one-hot の鍵で state の値を確かめる"],"引数":{},"戻り値":"なし","エラー":"なし"}
    def test_run_delta_update_returns_state(self):
        result = run_delta_update({"state": [0.0, 0.0], "key": [1.0, 0.0], "value": [7.0, 0.0], "beta": 1.0})
        self.assertEqual(result, {"state": [7.0, 0.0]})

    # {"責務":"デルタ則補助操作が dict 以外を拒否することを確かめる","処理":["文字列を渡して TypeError を確かめる"],"引数":{},"戻り値":"なし","エラー":"TypeError を期待"}
    def test_run_delta_update_rejects_non_dict(self):
        with self.assertRaises(TypeError):
            run_delta_update("state")

    # {"責務":"デルタ則補助操作が必要キーの不足を拒否することを確かめる","処理":["beta を欠いた dict で ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"ValueError を期待"}
    def test_run_delta_update_rejects_missing_key(self):
        with self.assertRaises(ValueError):
            run_delta_update({"state": [0.0], "key": [1.0], "value": [1.0]})

    # {"責務":"OPS 経由の呼び出しで下位関数の検査エラーが伝わることを確かめる","処理":["範囲外の beta を OPS から渡して ValueError を確かめる"],"引数":{},"戻り値":"なし","エラー":"ValueError を期待"}
    def test_ops_call_propagates_validation_error(self):
        with self.assertRaises(ValueError):
            OPS["utility_delta_update"]({"state": [0.0], "key": [1.0], "value": [1.0], "beta": 2.0})


if __name__ == "__main__":
    unittest.main()
