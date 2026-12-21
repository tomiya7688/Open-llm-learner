# wire_data_min_len_check の試験（unittest）。正常系（正しい組・同値）、範囲外（0・負数・最小が最大超過・両方不正）、必須キー欠落、型違い（文字列・float・None・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_data_min_len_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正しい最小と最大の組で ok が True になることを確かめる","最小が最大より大きい時に ok が False と problems の一件になることを確かめる","0 や負数の時に problems に入ることを確かめる","必須キー（min_len・max_len）が無い時に ValueError になることを確かめる","型が違う時（文字列・float・None・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_data_min_len_check as wire


class TestWireDataMinLenCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 最小が最大以下なら ok が True で problems は空
    def test_run_ok_when_min_not_greater_than_max(self):
        result = wire.run({"min_len": 1, "max_len": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 最小と最大が同じ値（1 と 1）の時は ok が True
    def test_run_ok_when_min_equals_max(self):
        result = wire.run({"min_len": 1, "max_len": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 最小が最大を超える時は ok が False で、その一件が problems に入る
    def test_run_min_greater_than_max_reports_one_problem(self):
        result = wire.run({"min_len": 5, "max_len": 3})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["最小の文字数が最大の文字数を超えている"])

    # 範囲外: 最小が 0 の時は「1 以上ではない」の問題になる
    def test_run_zero_min_reports_problem(self):
        result = wire.run({"min_len": 0, "max_len": 3})
        self.assertFalse(result["ok"])
        self.assertIn("最小の文字数は 1 以上ではない", result["problems"])

    # 範囲外: 最大が負数の時は「1 以上ではない」の問題になり、大小の問題は重ねない
    def test_run_negative_max_reports_only_range_problem(self):
        result = wire.run({"min_len": 2, "max_len": -4})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["最大の文字数は 1 以上ではない"])

    # 範囲外: 両方が 1 未満の時は、両方の範囲の問題が並ぶ
    def test_run_both_below_one_reports_two_problems(self):
        result = wire.run({"min_len": 0, "max_len": 0})
        self.assertFalse(result["ok"])
        self.assertEqual(
            result["problems"],
            ["最小の文字数は 1 以上ではない", "最大の文字数は 1 以上ではない"],
        )

    # 省略: params を省略すると空の dict とみなされ、min_len が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（min_len）が無い時は ValueError にする
    def test_run_missing_min_len_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"max_len": 3})

    # 必須キー（max_len）が無い時は ValueError にする
    def test_run_missing_max_len_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"min_len": 1})

    # 型が違う時（文字列・float・None）は ValueError にする
    def test_run_non_int_value_raises_value_error(self):
        for bad in ("3", 2.5, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"min_len": bad, "max_len": 5})
                with self.assertRaises(ValueError):
                    wire.run({"min_len": 1, "max_len": bad})

    # 型が違う時（bool）は int ではないので ValueError にする
    def test_run_bool_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"min_len": True, "max_len": 5})
        with self.assertRaises(ValueError):
            wire.run({"min_len": 1, "max_len": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"min_len": 1, "max_len": 2}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda min_len, max_len: True):
            out = wire.run({"min_len": 1, "max_len": 2})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"min_len": 5, "max_len": 3}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_data_min_len_check_op")


if __name__ == "__main__":
    unittest.main()
