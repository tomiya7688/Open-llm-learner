# wire_eval_regress_check の試験。正しい型での戻り値と、誤った入力での例外を確かめる。
# {"責務":"utility_eval_regress_check_op の run の戻り値と例外を検査する","処理":["正しい型の入力で ok と problems を確かめる","now が無い時の ValueError を確かめる","params が list の時の TypeError を確かめる","呼び出し元の params が変わらないことを確かめる"],"引数":"なし（unittest のテストメソッド）","戻り値":"なし","副作用":{"ファイル":"なし","通信":"なし"},"エラー":"検査が合わない時は unittest の失敗になる"}
import unittest

from wire_eval_regress_check import OP_NAME, run


class TestWireEvalRegressCheck(unittest.TestCase):
    # {"責務":"操作名と正しい入力での戻り値を検査する","処理":["OP_NAME を確かめる","下がり幅が 0.02 以上の時 ok が False になることを確かめる","下がらない時 ok が True になることを確かめる"],"引数":"self: unittest.TestCase","戻り値":"なし","副作用":{"ファイル":"なし","通信":"なし"},"エラー":"不一致は AssertionError"}
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_eval_regress_check_op")

    def test_returns_problem_when_score_drops(self):
        # 0.8 から 0.7 へは 0.1 下がるため、problems が入る
        result = run({"now": 0.7, "prev": 0.8})
        self.assertIsInstance(result, dict)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["性能が下がった"])

    def test_returns_ok_when_score_does_not_drop(self):
        # 0.8 から 0.85 へは上がっているため、problems は空
        result = run({"now": 0.85, "prev": 0.8})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # {"責務":"now が無い時に ValueError になることを検査する","処理":["prev だけ渡して ValueError を確かめる"],"引数":"self: unittest.TestCase","戻り値":"なし","副作用":{"ファイル":"なし","通信":"なし"},"エラー":"不一致は AssertionError"}
    def test_missing_now_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"prev": 0.8})

    # {"責務":"params が list の時に TypeError になることを検査する","処理":["list を渡して TypeError を確かめる"],"引数":"self: unittest.TestCase","戻り値":"なし","副作用":{"ファイル":"なし","通信":"なし"},"エラー":"不一致は AssertionError"}
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run([0.8, 0.7])

    # {"責務":"run が呼び出し元の params を変えないことを検査する","処理":["params の複製を渡し、実行後に一致するか確かめる"],"引数":"self: unittest.TestCase","戻り値":"なし","副作用":{"ファイル":"なし","通信":"なし"},"エラー":"不一致は AssertionError"}
    def test_params_not_modified(self):
        params = {"now": 0.7, "prev": 0.8}
        before = dict(params)
        run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
