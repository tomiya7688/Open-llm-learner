# wire_gpu_clock_check の試験（unittest）。正常系（範囲内の text）、範囲外（problems と空の text）、境界（100 と 5000）、必須キー欠落、省略、型違い（文字列・float・bool）、params の型違い、非 dict の結果の包み、float の引数への int 受け付け、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_gpu_clock_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True と整形済みの text になることを確かめる","範囲外の値で ok が False と problems・空の text になることを確かめる","境界の 100 と 5000 が受け付けられることを確かめる","必須キー（mhz）が無い時と省略された時に ValueError になることを確かめる","型が違う時（文字列・float・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","float の引数に int を渡した時に受け付けられることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_gpu_clock_check as wire


class TestWireGpuClockCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の値なら ok が True で、3 桁区切りの text になる
    def test_run_returns_formatted_text_when_in_range(self):
        result = wire.run({"mhz": 1800})
        self.assertEqual(result, {"ok": True, "problems": [], "text": "1,800 MHz"})

    # 範囲外（上限超え）: ok が False、problems に一件、text は空文字になる
    def test_run_above_max_returns_problem_and_empty_text(self):
        result = wire.run({"mhz": 6000})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertEqual(result["text"], "")

    # 範囲外（下限割れ）: ok が False、problems に一件、text は空文字になる
    def test_run_below_min_returns_problem_and_empty_text(self):
        result = wire.run({"mhz": 99})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertEqual(result["text"], "")

    # 境界: 下限の 100 と上限の 5000 は両端を含むので ok が True になる
    def test_run_accepts_both_boundaries(self):
        for mhz, text in ((100, "100 MHz"), (5000, "5,000 MHz")):
            with self.subTest(mhz=mhz):
                result = wire.run({"mhz": mhz})
                self.assertEqual(result, {"ok": True, "problems": [], "text": text})

    # 範囲外: 負の値も範囲外として problems で返し、例外にしない
    def test_run_negative_returns_problem_without_raising(self):
        result = wire.run({"mhz": -1})
        self.assertFalse(result["ok"])
        self.assertEqual(result["text"], "")

    # 省略: params を省略すると空の dict とみなされ、mhz が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（mhz）が無い時は ValueError にする
    def test_run_missing_mhz_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1800})

    # 型が違う時（bool）は整数の引数として ValueError にする
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"mhz": bad})

    # 型が違う時（float や文字列、None）は int ではないので ValueError にする
    def test_run_non_int_raises_value_error(self):
        for bad in (1800.0, "1800", None, [1800]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"mhz": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"mhz": 1800}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（対象の関数を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda mhz: 42):
            out = wire.run({"mhz": 1800})
        self.assertEqual(out, {"result": 42})

    # float の引数に int を渡した時は受け付ける（対象の関数を差し替えて確かめる）
    def test_float_slot_accepts_int(self):
        def target(x: float) -> dict:
            return {"x": x}

        with mock.patch.object(wire, "_TARGET", target):
            out = wire.run({"x": 3})
        self.assertEqual(out, {"x": 3})

    # float の引数に bool を渡した時は型違いとして ValueError にする（対象の関数を差し替えて確かめる）
    def test_float_slot_rejects_bool(self):
        def target(x: float) -> dict:
            return {"x": x}

        with mock.patch.object(wire, "_TARGET", target):
            with self.assertRaises(ValueError):
                wire.run({"x": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"mhz": 6000}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_gpu_clock_check_op")


if __name__ == "__main__":
    unittest.main()
