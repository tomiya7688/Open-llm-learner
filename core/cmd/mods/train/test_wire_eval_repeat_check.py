# wire_eval_repeat_check の試験（unittest）。範囲内・境界（1 と 20）・範囲外（0 と 21）、必須キー欠落、省略、型違い（bool・float・文字列）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_eval_repeat_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の回数で ok が True になることを確かめる","範囲の境界（1 と 20）が ok になることを確かめる","範囲外（0 と 21）で ok が False と問題の一覧になることを確かめる","params を省略した時に必須キー欠落の ValueError になることを確かめる","必須キー（repeat）が無い時に ValueError になることを確かめる","型が違う時（bool・float・文字列）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_eval_repeat_check as wire


class TestWireEvalRepeatCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内（5 回）なら ok が True で問題の一覧は空になる
    def test_run_in_range_is_ok(self):
        result = wire.run({"repeat": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限 1 回は ok が True になる
    def test_run_lower_bound_is_ok(self):
        result = wire.run({"repeat": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限 20 回は ok が True になる
    def test_run_upper_bound_is_ok(self):
        result = wire.run({"repeat": 20})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 0 回は ok が False になり、問題が一件の一覧になる
    def test_run_below_range_reports_problem(self):
        result = wire.run({"repeat": 0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 21 回は ok が False になり、問題が一件の一覧になる
    def test_run_above_range_reports_problem(self):
        result = wire.run({"repeat": 21})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外の負数も ok が False になる
    def test_run_negative_repeat_is_not_ok(self):
        result = wire.run({"repeat": -3})
        self.assertFalse(result["ok"])

    # 省略: params を省略すると空の dict とみなされ、repeat が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（repeat）が無い時は ValueError にする
    def test_run_missing_repeat_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 5})

    # 型が違う時（bool）は ValueError にする（True を 1 回とみなさない）
    def test_run_bool_repeat_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"repeat": bad})

    # 型が違う時（float・文字列・None）は ValueError にする
    def test_run_non_int_repeat_raises_value_error(self):
        for bad in (1.0, "5", None, [5]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"repeat": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"repeat": 5}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda repeat: 7):
            out = wire.run({"repeat": 5})
        self.assertEqual(out, {"result": 7})

    # 余分なキーは無視され、repeat だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"repeat": 3, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"repeat": 21}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_eval_repeat_check_op")


if __name__ == "__main__":
    unittest.main()
