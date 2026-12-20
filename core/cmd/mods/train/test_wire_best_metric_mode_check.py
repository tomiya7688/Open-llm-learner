# wire_best_metric_mode_check の試験。正常系、キー無し・型違いの ValueError、params が list の TypeError を確かめる。
# {"責務":"run の入出力規格（戻り値・エラー）を検査する","処理":["正常な mode で結果が返ることを確かめる","mode のキー無しで ValueError","mode の型違いで ValueError","params が list で TypeError"],"引数":{},"戻り値":{"型":"なし","内容":"unittest の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"試験の失敗は unittest が報告する"}}
import unittest

from wire_best_metric_mode_check import OP_NAME, run


# {"責務":"wire_best_metric_mode_check.run の規格を試験する","処理":["正常系の戻り値を確かめる","異常系の例外を確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験ケースの集まり"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"試験の失敗は unittest が報告する"}}
class WireBestMetricModeCheckTest(unittest.TestCase):
    # 正常な値（min と max）で ok:true の結果が返ることを確かめる
    def test_valid_mode_returns_result(self):
        self.assertEqual(run({"mode": "min"}), {"ok": True, "problems": []})
        self.assertEqual(run({"mode": "max"}), {"ok": True, "problems": []})

    # 許可されない文字列では ok:false が返ることを確かめる
    def test_invalid_string_returns_not_ok(self):
        result = run({"mode": "avg"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 操作の名前が規定の文字列であることを確かめる
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_best_metric_mode_check_op")

    # params を省略した時は mode が無いので ValueError になることを確かめる
    def test_omitted_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            run()

    # mode のキーが無い時は ValueError になることを確かめる
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # mode の型が str でない時は ValueError になることを確かめる
    def test_wrong_type_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"mode": 1})
        with self.assertRaises(ValueError):
            run({"mode": None})

    # params が list の時は TypeError になることを確かめる
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([("mode", "min")])

    # params が変更されないことを確かめる
    def test_params_not_modified(self):
        params = {"mode": "max"}
        run(params)
        self.assertEqual(params, {"mode": "max"})


if __name__ == "__main__":
    unittest.main()
