# wire_hidden_size_check の試験（unittest）。正常系（8 の倍数・8 の倍数でない）、境界（幅 1・幅 0 と負数）、必須キー欠落、型違い（bool・文字列・浮動小数点）、params の型違い（省略・list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_hidden_size_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["8 の倍数の幅で ok が True と空の problems になることを確かめる","8 の倍数でない幅で ok が False と既定の問題文になることを確かめる","幅 1 が問題あり、幅 8 が問題なしになることを確かめる","幅 0 と負数が neo 側の ValueError になることを確かめる","hidden_size が無い時に ValueError になることを確かめる","bool・文字列・浮動小数点の型違いが ValueError になることを確かめる","params が省略・list・None の時の扱い（空扱いの ValueError・TypeError）を確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_hidden_size_check as wire


class TestWireHiddenSizeCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 8 の倍数なら ok が True で problems が空の dict を返す
    def test_run_returns_ok_for_multiple_of_8(self):
        result = wire.run({"hidden_size": 64})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 8 の倍数でなければ ok が False で既定の問題文を一件返す
    def test_run_reports_problem_when_not_multiple_of_8(self):
        result = wire.run({"hidden_size": 60})
        self.assertEqual(result, {"ok": False, "problems": ["幅は 8 の倍数にする"]})

    # 境界: 幅 1 は 8 の倍数ではないので問題ありになる
    def test_run_hidden_size_one_is_problem(self):
        result = wire.run({"hidden_size": 1})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 境界: 幅 8 は 8 の倍数の最小値なので問題なしになる
    def test_run_hidden_size_eight_is_ok(self):
        result = wire.run({"hidden_size": 8})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 範囲外: 幅 0 と負数は neo 側の ValueError がそのまま出る
    def test_run_zero_or_negative_raises_value_error(self):
        for bad in (0, -8):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"hidden_size": bad})

    # 省略: params を省略すると空の dict とみなされ、hidden_size が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（hidden_size）が無い時は ValueError にする
    def test_run_missing_hidden_size_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 8})

    # 型が違う時（bool）は int の型違いとして ValueError にする
    def test_run_bool_hidden_size_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"hidden_size": bad})

    # 型が違う時（文字列・浮動小数点・None）は ValueError にする
    def test_run_non_int_hidden_size_raises_value_error(self):
        for bad in ("64", 64.0, None, [64]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"hidden_size": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"hidden_size": 8}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda hidden_size: True):
            out = wire.run({"hidden_size": 8})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"hidden_size": 60}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_hidden_size_check_op")


if __name__ == "__main__":
    unittest.main()
