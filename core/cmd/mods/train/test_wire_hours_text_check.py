# wire_hours_text_check の試験（unittest）。正常系（小数・整数）、境界（0 と 1000）、範囲外（負数・超過・NaN・無限大）、四捨五入、省略と必須キー欠落、型違い（文字列・None・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_hours_text_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["小数の時間が「約 X 時間」になることを確かめる","整数の時間も受け付けることを確かめる","範囲の両端（0 と 1000）が有効になることを確かめる","範囲外（負数・超過・NaN・無限大）が ok False と空の text になることを確かめる","2.25 が 2.3 に、2.24 が 2.2 になることを確かめる","params を省略した時と必須キー欠落の時に ValueError になることを確かめる","型が違う時（文字列・None・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_hours_text_check as wire


class TestWireHoursTextCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 小数の時間は「約 X 時間」の text を持つ ok の結果になる
    def test_run_returns_text_for_float(self):
        result = wire.run({"hours": 2.5})
        self.assertEqual(result, {"ok": True, "problems": [], "text": "約 2.5 時間"})

    # 正常系: 整数の時間も受け付け、小数 1 桁の text になる
    def test_run_accepts_int(self):
        result = wire.run({"hours": 3})
        self.assertEqual(result, {"ok": True, "problems": [], "text": "約 3.0 時間"})

    # 境界: 下限 0 と上限 1000 はどちらも有効である
    def test_run_accepts_both_bounds(self):
        self.assertEqual(wire.run({"hours": 0})["text"], "約 0.0 時間")
        self.assertEqual(wire.run({"hours": 1000})["text"], "約 1000.0 時間")

    # 境界: -0.0 は 0 と同じく「約 0.0 時間」になる
    def test_run_negative_zero_becomes_zero_text(self):
        self.assertEqual(wire.run({"hours": -0.0})["text"], "約 0.0 時間")

    # 範囲外: 負数と 1000 を超える値は ok False・problems 一件・空の text になる
    def test_run_out_of_range_returns_problem(self):
        for bad in (-1, -0.1, 1000.5, 1001):
            with self.subTest(bad=bad):
                result = wire.run({"hours": bad})
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)
                self.assertEqual(result["text"], "")

    # 範囲外: NaN と無限大は範囲外として扱われ、ok False になる
    def test_run_nan_and_infinity_are_out_of_range(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(bad=bad):
                result = wire.run({"hours": bad})
                self.assertFalse(result["ok"])
                self.assertEqual(result["text"], "")

    # 丸め: 小数 1 桁の四捨五入は .5 を切り上げる（2.25 は 2.3、2.24 は 2.2）
    def test_run_rounds_half_up(self):
        self.assertEqual(wire.run({"hours": 2.25})["text"], "約 2.3 時間")
        self.assertEqual(wire.run({"hours": 2.24})["text"], "約 2.2 時間")

    # 省略: params を省略すると空の dict とみなされ、hours が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（hours）が無い時は ValueError にする
    def test_run_missing_hours_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1.0})

    # 型が違う時（文字列・None・リスト）は ValueError にする
    def test_run_non_numeric_hours_raises_value_error(self):
        for bad in ("2", None, [1.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"hours": bad})

    # 型が違う時（bool）は数値として扱わず ValueError にする
    def test_run_bool_hours_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"hours": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"hours": 1.0}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda hours: "約 1.0 時間"):
            out = wire.run({"hours": 1.0})
        self.assertEqual(out, {"result": "約 1.0 時間"})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"hours": 2.5, "extra": "x"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_hours_text_check_op")


if __name__ == "__main__":
    unittest.main()
