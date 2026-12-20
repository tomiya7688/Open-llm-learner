# wire_budget_check の試験（unittest）。正常系、必須キー欠落、型違い、範囲外、params の型違い、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_budget_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正常な数値で結果が返ることを確かめる","予算超過と既定値の省略を確かめる","必須キーが無い時に ValueError になることを確かめる","型が違う時（bool を含む）に ValueError になることを確かめる","範囲外の値で ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_budget_check as wire


class TestWireBudgetCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 使用量が予算以下なら ok になる
    def test_run_returns_ok_within_budget(self):
        result = wire.run({"used": 5, "budget": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 使用量が予算ちょうどなら ok になる（境界）
    def test_run_returns_ok_at_budget_boundary(self):
        result = wire.run({"used": 10, "budget": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 予算を超えたら ok が False で、problems に一件入る
    def test_run_reports_problem_over_budget(self):
        result = wire.run({"used": 11, "budget": 10})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 正常系: params を省略した時は空の dict として扱い、必須キー欠落の ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（used または budget）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        for params in ({}, {"used": 1}, {"budget": 1}):
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 型が違う時（int でない値や bool）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (None, 1.5, "3", [3], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"used": bad, "budget": 10})
                with self.assertRaises(ValueError):
                    wire.run({"used": 1, "budget": bad})

    # 範囲外の値（used が負、budget が 0 未満）は neo_budget_check の ValueError がそのまま出る
    def test_run_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"used": -1, "budget": 10})
        with self.assertRaises(ValueError):
            wire.run({"used": 1, "budget": 0})

    # params が list や None の時は TypeError にする
    def test_run_non_dict_params_raises_type_error(self):
        for bad in (["used", "budget"], None, "used"):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    wire.run(bad)

    # params は変更されない
    def test_run_does_not_mutate_params(self):
        params = {"used": 3, "budget": 10}
        wire.run(params)
        self.assertEqual(params, {"used": 3, "budget": 10})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_budget_check_op")


if __name__ == "__main__":
    unittest.main()
