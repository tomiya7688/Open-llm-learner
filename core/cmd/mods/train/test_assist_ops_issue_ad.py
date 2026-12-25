"""assist_ops_issue_ad.py の単体試験です。"""

import unittest

import assist_ops_issue_ad


# {"責務":"assist_ops_issue_ad の操作の入口と検査を検証する","処理":["対応表の内容を確かめる","比較と見積もりの結果の形を確かめる","型と欠落の誤りで例外が出ることを確かめる"],"引数":{},"戻り値":"なし（unittest の結果で判定）","エラー":"検証に失敗した場合は unittest が失敗として報告する"}
class AssistOpsIssueAdTest(unittest.TestCase):
    # 比較用の既知の入力です。
    STOP_PARAMS = {
        "losses": [4.0, 3.0, 2.0, 1.0, 1.0, 1.0, 1.0],
        "max_steps": 100,
        "patience": 2,
        "min_delta": 0.5,
        "time_per_step": 1.0,
        "time_budget": 100.0,
    }

    # 見積もり用の既知の入力です。
    BYTES_PARAMS = {"params_count": 1000, "activation_count": 500, "dtype": "fp16"}

    # {"責務":"対応表が2つの操作名を正しい関数に結びつけることを確かめる","処理":["OPS のキーを確かめる","各値が対応する関数であることを確かめる"],"引数":{},"戻り値":"なし","エラー":"対応が違う場合は失敗する"}
    def test_ops_table_maps_both_operations(self):
        self.assertEqual(
            set(assist_ops_issue_ad.OPS.keys()),
            {"utility_stop_compare", "utility_activation_bytes"},
        )
        self.assertIs(assist_ops_issue_ad.OPS["utility_stop_compare"], assist_ops_issue_ad.run_stop_compare)
        self.assertIs(assist_ops_issue_ad.OPS["utility_activation_bytes"], assist_ops_issue_ad.run_activation_bytes)

    # {"責務":"比較操作が result の下に3方針の結果を返すことを確かめる","処理":["既知の入力で比較操作を呼ぶ","result に fixed・plateau・time があり、停止点が期待どおりか確かめる"],"引数":{},"戻り値":"なし","エラー":"形式や値が違う場合は失敗する"}
    def test_stop_compare_returns_result_with_three_policies(self):
        got = assist_ops_issue_ad.run_stop_compare(self.STOP_PARAMS)
        self.assertEqual(set(got.keys()), {"result"})
        self.assertEqual(set(got["result"].keys()), {"fixed", "plateau", "time"})
        self.assertEqual(got["result"]["fixed"]["stop_step"], 7)
        self.assertEqual(got["result"]["plateau"]["stop_step"], 6)

    # {"責務":"見積もり操作が estimate の下に型つきの見積もりを返すことを確かめる","処理":["既知の入力で見積もり操作を呼ぶ","weights 4000・activations 1000・total 5000 になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が違う場合は失敗する"}
    def test_activation_bytes_returns_estimate(self):
        got = assist_ops_issue_ad.run_activation_bytes(self.BYTES_PARAMS)
        self.assertEqual(got, {"estimate": {"weights": 4000, "activations": 1000, "total": 5000}})

    # {"責務":"dict でない params を両操作で拒否することを確かめる","処理":["list を渡して両操作を呼ぶ","TypeError が出ることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_non_dict_params_raise_type_error(self):
        with self.assertRaises(TypeError):
            assist_ops_issue_ad.run_stop_compare([1, 2])
        with self.assertRaises(TypeError):
            assist_ops_issue_ad.run_activation_bytes("fp16")

    # {"責務":"比較操作の必須項目の欠落を日本語の ValueError で知らせることを確かめる","処理":["losses を除いた入力で呼ぶ","ValueError が出て、メッセージに項目名が含まれることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_stop_compare_missing_key_raises_value_error(self):
        params = dict(self.STOP_PARAMS)
        del params["losses"]
        with self.assertRaises(ValueError) as ctx:
            assist_ops_issue_ad.run_stop_compare(params)
        self.assertIn("losses", str(ctx.exception))

    # {"責務":"見積もり操作の必須項目の欠落を ValueError で知らせることを確かめる","処理":["dtype を除いた入力で呼ぶ","ValueError が出ることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_activation_bytes_missing_key_raises_value_error(self):
        params = dict(self.BYTES_PARAMS)
        del params["dtype"]
        with self.assertRaises(ValueError) as ctx:
            assist_ops_issue_ad.run_activation_bytes(params)
        self.assertIn("dtype", str(ctx.exception))

    # {"責務":"値の不正は下位の関数の例外がそのまま出ることを確かめる","処理":["対応しない型で見積もり操作を呼ぶ","ValueError が出ることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_activation_bytes_invalid_dtype_propagates(self):
        params = dict(self.BYTES_PARAMS, dtype="fp64")
        with self.assertRaises(ValueError):
            assist_ops_issue_ad.run_activation_bytes(params)


if __name__ == "__main__":
    unittest.main()
