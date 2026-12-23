# wire_json_indent_check の試験（unittest）。正常系（範囲内で ok）、範囲外（problems 付きの失敗）、境界（1 と 8、0 と 9）、省略と必須キー欠落、型違い（bool・文字列・None・float）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_json_indent_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の indent で ok が True と problems の空一覧になることを確かめる","範囲外の indent で ok が False と問題の一件になることを確かめる","境界の 1 と 8 は範囲内、0 と 9 は範囲外になることを確かめる","params が省略された時に indent の欠落で ValueError になることを確かめる","必須キー（indent）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・None・float）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_json_indent_check as wire


class TestWireJsonIndentCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内（4）なら ok が True で problems は空の dict を返す
    def test_run_returns_ok_for_in_range_indent(self):
        result = wire.run({"indent": 4})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限 1 と上限 8 は範囲内なので ok が True になる
    def test_run_accepts_both_range_bounds(self):
        for good in (1, 8):
            with self.subTest(indent=good):
                self.assertEqual(wire.run({"indent": good}), {"ok": True, "problems": []})

    # 範囲外: 下限の外（0）と上限の外（9）は ok が False で問題が一件になる
    def test_run_reports_problem_outside_range(self):
        for bad in (0, 9, -3, 100):
            with self.subTest(indent=bad):
                result = wire.run({"indent": bad})
                self.assertFalse(result["ok"])
                self.assertEqual(result["problems"], ["インデント幅が範囲外"])

    # 範囲外: 返り値は neo 側の結果そのものなので、dict のまま返る
    def test_run_returns_neo_dict_unchanged(self):
        result = wire.run({"indent": 2})
        self.assertIsInstance(result, dict)
        self.assertEqual(set(result), {"ok", "problems"})

    # 省略: params を省略すると空の dict とみなされ、indent が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（indent）が無い時は ValueError にする
    def test_run_missing_indent_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 4})

    # 型が違う時（bool）は、int として扱わず ValueError にする
    def test_run_bool_indent_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(indent=bad):
                with self.assertRaises(ValueError):
                    wire.run({"indent": bad})

    # 型が違う時（文字列・None・float）は ValueError にする
    def test_run_non_int_indent_raises_value_error(self):
        for bad in ("4", None, 4.0, [4]):
            with self.subTest(indent=bad):
                with self.assertRaises(ValueError):
                    wire.run({"indent": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([4])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda indent: True):
            out = wire.run({"indent": 4})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"indent": 4}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_json_indent_check_op")


if __name__ == "__main__":
    unittest.main()
