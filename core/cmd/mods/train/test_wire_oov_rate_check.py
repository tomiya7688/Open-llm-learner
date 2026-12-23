# wire_oov_rate_check の試験（unittest）。正常系（許容内・許容超）、境界（0.05 ちょうど・0 と 1）、int の受け入れ、必須キー欠落、型違い（bool・文字列・None）、範囲外と非有限の値、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_oov_rate_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["割合が 0.05 以下の時に ok が True で problems が空になることを確かめる","割合が 0.05 を超える時に「未知語が多い」を一件含むことを確かめる","境界の 0.05 ちょうどと、0・1 を確かめる","int の 0 と 1 を float の引数として受け入れることを確かめる","必須キー（rate）が無い時と省略時に ValueError になることを確かめる","型が違う時（bool・文字列・None）に ValueError になることを確かめる","範囲外（負・1 超）と非有限（nan・inf）の値を neo 側の ValueError で確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_oov_rate_check as wire


class TestWireOovRateCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 割合が 0.05 以下なら ok が True で problems が空の dict を返す
    def test_run_ok_when_rate_within_limit(self):
        result = wire.run({"rate": 0.01})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 割合が 0.05 を超えると ok が False で「未知語が多い」を一件含む
    def test_run_problem_when_rate_over_limit(self):
        result = wire.run({"rate": 0.2})
        self.assertEqual(result, {"ok": False, "problems": ["未知語が多い"]})

    # 境界: 0.05 ちょうどは許容内として ok が True になる
    def test_run_boundary_rate_at_limit_is_ok(self):
        result = wire.run({"rate": 0.05})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 0.05 のすぐ上（0.0501）は許容超として ok が False になる
    def test_run_boundary_just_above_limit_is_problem(self):
        result = wire.run({"rate": 0.0501})
        self.assertFalse(result["ok"])

    # 境界: 0 と 1 はどちらも範囲内の値として扱われ、0 は ok、1 は許容超になる
    def test_run_boundary_zero_and_one(self):
        self.assertEqual(wire.run({"rate": 0.0}), {"ok": True, "problems": []})
        self.assertEqual(wire.run({"rate": 1.0}), {"ok": False, "problems": ["未知語が多い"]})

    # 受け入れ: float の引数には int の 0 と 1 も受け入れる
    def test_run_accepts_int_for_float_slot(self):
        self.assertEqual(wire.run({"rate": 0}), {"ok": True, "problems": []})
        self.assertEqual(wire.run({"rate": 1}), {"ok": False, "problems": ["未知語が多い"]})

    # 省略: params を省略すると空の dict とみなされ、rate が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（rate）が無い時は ValueError にする
    def test_run_missing_rate_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 0.1})

    # 型違い: bool（True・False）は数値として扱わず ValueError にする
    def test_run_bool_rate_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"rate": bad})

    # 型違い: 文字列・None は ValueError にする
    def test_run_non_numeric_rate_raises_value_error(self):
        for bad in ("0.1", None, [0.1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"rate": bad})

    # 範囲外: 負の値と 1 を超える値は neo 側の ValueError がそのまま出る
    def test_run_out_of_range_raises_value_error(self):
        for bad in (-0.1, 1.5):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"rate": bad})

    # 範囲外: nan と inf は非有限として neo 側の ValueError がそのまま出る
    def test_run_non_finite_rate_raises_value_error(self):
        for bad in (float("nan"), float("inf")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"rate": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"rate": 0.1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda rate: True):
            out = wire.run({"rate": 0.1})
        self.assertEqual(out, {"result": True})

    # 戻り値が既に dict の時は包まずそのまま返す
    def test_run_returns_dict_result_as_is(self):
        sentinel = {"ok": True, "problems": [], "extra": 1}
        with mock.patch.object(wire, "_TARGET", lambda rate: sentinel):
            out = wire.run({"rate": 0.1})
        self.assertIs(out, sentinel)

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"rate": 0.2}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_oov_rate_check_op")


if __name__ == "__main__":
    unittest.main()
