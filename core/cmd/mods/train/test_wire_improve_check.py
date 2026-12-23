# wire_improve_check の試験（unittest）。正常系（更新する・しない）、同じ値、int の受け入れ、bool・文字列の型違い、必須キー欠落、負・nan・inf（neo 側の ValueError）、params の型違い（list・None・省略）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_improve_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["今回の値が最良より小さい時に improved が True になることを確かめる","同じ値・大きい値の時に improved が False になることを確かめる","int を float の引数に渡せることを確かめる","bool や文字列の型違いが ValueError になることを確かめる","必須キー（current・best）が無い時に ValueError になることを確かめる","負・nan・inf が neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_improve_check as wire


class TestWireImproveCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 今回の値が最良より小さい時は更新とし、「最良を更新」の文言を返す
    def test_run_marks_improved_when_current_is_smaller(self):
        result = wire.run({"current": 0.5, "best": 1.0})
        self.assertEqual(result, {"improved": True, "text": "最良を更新"})

    # 境界: 同じ値は改善ではないため、更新しない扱いにする
    def test_run_equal_values_are_not_improved(self):
        result = wire.run({"current": 0.25, "best": 0.25})
        self.assertEqual(result, {"improved": False, "text": "最良を更新せず"})

    # 範囲外: 今回の値が最良より大きい時は更新しない
    def test_run_larger_current_is_not_improved(self):
        result = wire.run({"current": 2.0, "best": 1.0})
        self.assertEqual(result, {"improved": False, "text": "最良を更新せず"})

    # 型: float の引数には int も受け入れる（int 同士でも動く）
    def test_run_accepts_int_for_float_slots(self):
        self.assertEqual(
            wire.run({"current": 1, "best": 2}),
            {"improved": True, "text": "最良を更新"},
        )
        self.assertEqual(
            wire.run({"current": 3, "best": 2.5}),
            {"improved": False, "text": "最良を更新せず"},
        )

    # 境界: 0 は負ではないため受け入れ、0 より小さい最良には更新されない
    def test_run_zero_is_accepted(self):
        result = wire.run({"current": 0, "best": 0.1})
        self.assertEqual(result, {"improved": True, "text": "最良を更新"})

    # 型違い: bool は数値として扱わず、current に bool が来たら ValueError にする
    def test_run_bool_current_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"current": True, "best": 1.0})

    # 型違い: bool は数値として扱わず、best に bool が来たら ValueError にする
    def test_run_bool_best_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"current": 0.5, "best": False})

    # 型違い: 文字列や None など数値でない値は ValueError にする
    def test_run_non_numeric_values_raise_value_error(self):
        for bad in ("0.5", None, [0.5]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"current": bad, "best": 1.0})

    # 必須キー（current）が無い時は ValueError にする
    def test_run_missing_current_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"best": 1.0})

    # 必須キー（best）が無い時は ValueError にする
    def test_run_missing_best_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"current": 0.5})

    # 範囲外: 負の値は neo 側の ValueError がそのまま出る
    def test_run_negative_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"current": -0.1, "best": 1.0})

    # 範囲外: nan と inf は neo 側の ValueError がそのまま出る
    def test_run_nan_and_inf_raise_value_error(self):
        for bad in (float("nan"), float("inf")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"current": bad, "best": 1.0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([0.5, 1.0])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda current, best: True):
            out = wire.run({"current": 0.5, "best": 1.0})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない（余分なキーも含めて元のまま）
    def test_run_does_not_modify_params(self):
        params = {"current": 0.5, "best": 1.0, "extra": "x"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_improve_check_op")


if __name__ == "__main__":
    unittest.main()
