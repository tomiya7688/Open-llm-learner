# wire_eps_check の試験（unittest）。正常系（範囲内）、境界（0 と 1e-3）、範囲外（大きい値・NaN・int）、必須キー欠落、型違い（bool・文字列・None）、params の型違い（list・None）、省略時の扱い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_eps_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の eps で ok が True になることを確かめる","境界の 0（範囲外）と 1e-3（範囲内）の扱いを確かめる","範囲外の値・NaN で ok が False と problems の説明になることを確かめる","int を float の枠で受け入れることを確かめる","必須キー（eps）が無い時と params を省略した時に ValueError になることを確かめる","型が違う時（bool・文字列・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import math
import unittest
from unittest import mock

import wire_eps_check as wire


class TestWireEpsCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 0 より大きく 1e-3 以下の値なら ok が True で problems は空になる
    def test_run_ok_for_value_in_range(self):
        result = wire.run({"eps": 1e-4})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 1e-3 ちょうどは範囲内として ok が True になる
    def test_run_ok_at_upper_boundary(self):
        result = wire.run({"eps": 1e-3})
        self.assertTrue(result["ok"])

    # 境界: 0 は範囲外（0 より大きくない）として ok が False になり、問題の説明が一件入る
    def test_run_not_ok_at_zero(self):
        result = wire.run({"eps": 0.0})
        self.assertEqual(result, {"ok": False, "problems": ["下駄の値が範囲外"]})

    # 範囲外: 1e-3 を超える値は ok が False になる
    def test_run_not_ok_above_upper_boundary(self):
        result = wire.run({"eps": 0.01})
        self.assertEqual(result, {"ok": False, "problems": ["下駄の値が範囲外"]})

    # 範囲外: 負の値は ok が False になる
    def test_run_not_ok_for_negative_value(self):
        result = wire.run({"eps": -1e-4})
        self.assertFalse(result["ok"])

    # 範囲外: NaN は比較が偽になるため ok が False になる
    def test_run_not_ok_for_nan(self):
        result = wire.run({"eps": math.nan})
        self.assertEqual(result, {"ok": False, "problems": ["下駄の値が範囲外"]})

    # 型: int は float の枠に受け入れ、neo 側へそのまま渡して範囲外として返す
    def test_run_accepts_int_and_passes_it_through(self):
        with mock.patch.object(wire, "_TARGET", lambda eps: {"ok": True, "problems": [], "eps": eps}) as fake:
            out = wire.run({"eps": 1})
        self.assertEqual(out, {"ok": True, "problems": [], "eps": 1})
        self.assertIsInstance(out["eps"], int)

    # 型: int の値も neo 側で範囲外として ok が False になる（wire 層で弾かない）
    def test_run_int_out_of_range_is_not_ok(self):
        result = wire.run({"eps": 2})
        self.assertFalse(result["ok"])

    # 省略: params を省略すると空の dict とみなされ、eps が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（eps）が無い時は ValueError にする
    def test_run_missing_eps_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1e-4})

    # 型違い: bool は数値として扱わず ValueError にする
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"eps": bad})

    # 型違い: 文字列・None・リストは ValueError にする
    def test_run_non_numeric_raises_value_error(self):
        for bad in ("0.001", None, [1e-4]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"eps": bad})

    # params が list の時は dict ではないので TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"eps": 1e-4}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda eps: True):
            out = wire.run({"eps": 1e-4})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"eps": 1e-4}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_eps_check_op")


if __name__ == "__main__":
    unittest.main()
