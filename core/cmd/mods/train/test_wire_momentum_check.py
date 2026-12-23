# wire_momentum_check の試験（unittest）。正常系（範囲内・境界）、範囲外、int の受け入れ、NaN、必須キー欠落、型違い（文字列・None・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_momentum_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True と problems の空一覧になることを確かめる","0.0 と 0.99 の境界が ok になることを確かめる","範囲外（1.0・負の値）で ok が False と「運動量が範囲外」になることを確かめる","NaN が範囲外として ok が False になることを確かめる","int を float の引数として受け入れることを確かめる","params を省略すると必須キー不足で ValueError になることを確かめる","必須キー（momentum）が無い時に ValueError になることを確かめる","型が違う時（文字列・None・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","余分なキーは無視されることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_momentum_check as wire

OUT_OF_RANGE = {"ok": False, "problems": ["運動量が範囲外"]}


class TestWireMomentumCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の値なら ok が True で problems は空の一覧になる
    def test_run_returns_ok_inside_range(self):
        result = wire.run({"momentum": 0.5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 0.0 と 0.99 は範囲に含まれるので ok になる
    def test_run_accepts_both_boundaries(self):
        for value in (0.0, 0.99):
            with self.subTest(value=value):
                self.assertEqual(wire.run({"momentum": value})["ok"], True)

    # 範囲外: 0.99 を超える値は ok が False で「運動量が範囲外」になる
    def test_run_rejects_above_range(self):
        self.assertEqual(wire.run({"momentum": 1.0}), OUT_OF_RANGE)

    # 範囲外: 負の値は ok が False で「運動量が範囲外」になる
    def test_run_rejects_negative(self):
        self.assertEqual(wire.run({"momentum": -0.01}), OUT_OF_RANGE)

    # 範囲外: NaN は比較が偽になるので ok が False になる
    def test_run_rejects_nan(self):
        self.assertEqual(wire.run({"momentum": float("nan")}), OUT_OF_RANGE)

    # 型: int は float の引数として受け入れ、0 は ok になる
    def test_run_accepts_int_for_float_slot(self):
        self.assertEqual(wire.run({"momentum": 0}), {"ok": True, "problems": []})

    # 型: int の 1 は範囲外（0.99 を超える）として ok が False になる
    def test_run_int_out_of_range_is_reported(self):
        self.assertEqual(wire.run({"momentum": 1}), OUT_OF_RANGE)

    # 省略: params を省略すると空の dict とみなされ、momentum が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（momentum）が無い時は ValueError にする
    def test_run_missing_momentum_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 0.5})

    # 型が違う時（文字列・None・リスト）は ValueError にする
    def test_run_non_number_raises_value_error(self):
        for bad in ("0.5", None, [0.5]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"momentum": bad})

    # 型が違う時（bool）は int や float の引数として ValueError にする
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"momentum": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"momentum": 0.5}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda momentum: True):
            out = wire.run({"momentum": 0.5})
        self.assertEqual(out, {"result": True})

    # 余分なキーは無視され、momentum だけが使われる
    def test_run_ignores_extra_keys(self):
        result = wire.run({"momentum": 0.5, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"momentum": 1.5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_momentum_check_op")


if __name__ == "__main__":
    unittest.main()
