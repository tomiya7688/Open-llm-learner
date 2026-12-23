# wire_quant_bits_check の試験（unittest）。許可値の正常系、許可外（範囲外・境界）の問題あり、必須キー欠落、型違い（bool・文字列・小数・None）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_quant_bits_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["許可値（4・8・16・32）で ok が True の結果になることを確かめる","許可外の値で ok が False と問題の一覧になることを確かめる","境界（0・負・64）が許可外になることを確かめる","必須キー（bits）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・小数・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_quant_bits_check as wire


class TestWireQuantBitsCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 許可値（4・8・16・32）は ok が True で問題が空になる
    def test_run_allowed_bits_are_ok(self):
        for bits in (4, 8, 16, 32):
            with self.subTest(bits=bits):
                out = wire.run({"bits": bits})
                self.assertEqual(out, {"ok": True, "bits": bits, "problems": []})

    # 範囲外: 許可されない 3 は ok が False で問題が一件になる
    def test_run_not_allowed_bits_reports_problem(self):
        out = wire.run({"bits": 3})
        self.assertFalse(out["ok"])
        self.assertEqual(out["bits"], 3)
        self.assertEqual(len(out["problems"]), 1)

    # 境界: 0・負の値・64 も許可外として問題が入り、例外にはならない
    def test_run_boundary_values_are_not_allowed(self):
        for bits in (0, -8, 64):
            with self.subTest(bits=bits):
                out = wire.run({"bits": bits})
                self.assertFalse(out["ok"])
                self.assertEqual(len(out["problems"]), 1)

    # 省略: params を省略すると空の dict とみなされ、bits が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（bits）が無い時は ValueError にする
    def test_run_missing_bits_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 8})

    # 型が違う時（bool）は bool を int として扱わず ValueError にする
    def test_run_bool_bits_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"bits": bad})

    # 型が違う時（文字列・小数・None）は ValueError にする
    def test_run_non_int_bits_raises_value_error(self):
        for bad in ("8", 8.0, None, [8]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"bits": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([8])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda bits: True):
            out = wire.run({"bits": 8})
        self.assertEqual(out, {"result": True})

    # 余分なキーは無視され、bits だけで結果が決まる
    def test_run_ignores_extra_keys(self):
        out = wire.run({"bits": 16, "extra": "x"})
        self.assertEqual(out, {"ok": True, "bits": 16, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"bits": 3}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_quant_bits_check_op")


if __name__ == "__main__":
    unittest.main()
