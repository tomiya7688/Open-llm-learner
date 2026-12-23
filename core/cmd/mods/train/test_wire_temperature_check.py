# wire_temperature_check の試験（unittest）。正常系（範囲内・int 受け付け・境界）、範囲外（下限・上限・NaN・無限大）、必須キー欠落、型違い（bool・文字列・None）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_temperature_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の温度で ok が True になることを確かめる","int を float 枠として受け付けることを確かめる","0.0 と 2.0 の境界が範囲内になることを確かめる","範囲外・NaN・無限大で ok が False と問題の説明になることを確かめる","必須キー（temperature）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_temperature_check as wire


class TestWireTemperatureCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の温度なら ok が True で問題の一覧は空になる
    def test_run_in_range_is_ok(self):
        result = wire.run({"temperature": 0.7})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: int の温度も float 枠として受け付けられる
    def test_run_accepts_int(self):
        result = wire.run({"temperature": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限 0.0 と上限 2.0 はどちらも範囲内として ok になる
    def test_run_boundaries_are_ok(self):
        for value in (0.0, 2.0):
            with self.subTest(value=value):
                self.assertTrue(wire.run({"temperature": value})["ok"])

    # 範囲外: 下限より小さい値は ok が False で、問題が一件になる
    def test_run_below_minimum_is_not_ok(self):
        result = wire.run({"temperature": -0.1})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 上限より大きい値は ok が False で、問題が一件になる
    def test_run_above_maximum_is_not_ok(self):
        result = wire.run({"temperature": 2.5})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: NaN は有限な値でないため ok が False になる
    def test_run_nan_is_not_ok(self):
        result = wire.run({"temperature": float("nan")})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 無限大は有限な値でないため ok が False になる
    def test_run_infinity_is_not_ok(self):
        result = wire.run({"temperature": float("inf")})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 省略: params を省略すると空の dict とみなされ、temperature が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（temperature）が無い時は ValueError にする
    def test_run_missing_temperature_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1.0})

    # 型が違う時（bool）は温度として扱わず ValueError にする
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"temperature": bad})

    # 型が違う時（文字列・None・リスト）は ValueError にする
    def test_run_non_number_raises_value_error(self):
        for bad in ("0.5", None, [0.5]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"temperature": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"temperature": 1.0}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda temperature: 0.5):
            out = wire.run({"temperature": 1.0})
        self.assertEqual(out, {"result": 0.5})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"temperature": 3.0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_temperature_check_op")


if __name__ == "__main__":
    unittest.main()
