# wire_gpu_percent_check の試験（unittest）。正常系（段階の分類）、境界値（30・70・90 は上の段階）、整数の受け付け、範囲外・NaN（neo 側の ok=False をそのまま返す）、必須キー欠落、型違い（文字列・None・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_gpu_percent_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正常な使用率で ok と段階が期待どおりになることを確かめる","段階の境界値（30・70・90）が上の段階になることを確かめる","int の使用率を受け付けることを確かめる","範囲外と NaN で neo 側の ok=False と空の段階が返ることを確かめる","必須キー（percent）が無い時と params を省略した時に ValueError になることを確かめる","型が違う時（文字列・None・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_gpu_percent_check as wire


class TestWireGpuPercentCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 50.0 は「中」として ok=True、問題なし、段階「中」を返す
    def test_run_returns_ok_with_level(self):
        result = wire.run({"percent": 50.0})
        self.assertEqual(result, {"ok": True, "problems": [], "level": "中"})

    # 正常系: 低い使用率（10.0）は「低」になる
    def test_run_low_level(self):
        result = wire.run({"percent": 10.0})
        self.assertEqual(result["level"], "低")
        self.assertTrue(result["ok"])

    # 境界: 29.9 は「低」、30.0 は「中」（境界ちょうどは上の段階）
    def test_run_boundary_low_mid(self):
        self.assertEqual(wire.run({"percent": 29.9})["level"], "低")
        self.assertEqual(wire.run({"percent": 30.0})["level"], "中")

    # 境界: 69.9 は「中」、70.0 は「高」
    def test_run_boundary_mid_high(self):
        self.assertEqual(wire.run({"percent": 69.9})["level"], "中")
        self.assertEqual(wire.run({"percent": 70.0})["level"], "高")

    # 境界: 89.9 は「高」、90.0 と 100.0 は「最高」
    def test_run_boundary_high_top(self):
        self.assertEqual(wire.run({"percent": 89.9})["level"], "高")
        self.assertEqual(wire.run({"percent": 90.0})["level"], "最高")
        self.assertEqual(wire.run({"percent": 100.0})["level"], "最高")

    # 整数: int の使用率（95）は float の枠として受け付け、「最高」になる
    def test_run_accepts_int_for_float_slot(self):
        result = wire.run({"percent": 95})
        self.assertEqual(result, {"ok": True, "problems": [], "level": "最高"})

    # 範囲外: 101 は neo 側で ok=False と問題の一件、段階は空文字になる
    def test_run_out_of_range_returns_problem(self):
        result = wire.run({"percent": 101.0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertEqual(result["level"], "")

    # 範囲外: 負の値も neo 側で ok=False になる
    def test_run_negative_returns_problem(self):
        result = wire.run({"percent": -0.5})
        self.assertFalse(result["ok"])
        self.assertEqual(result["level"], "")

    # 範囲外: NaN と無限大は neo 側で ok=False になる（ValueError にはしない）
    def test_run_nan_and_inf_return_problem(self):
        for bad in (float("nan"), float("inf")):
            with self.subTest(bad=bad):
                result = wire.run({"percent": bad})
                self.assertFalse(result["ok"])
                self.assertEqual(result["level"], "")

    # 必須キー（percent）が無い時は ValueError にする
    def test_run_missing_percent_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 50.0})

    # 省略: params を省略すると空の dict とみなされ、percent が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型違い: bool は数値として扱わず ValueError にする
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"percent": bad})

    # 型違い: 文字列・None・リストは ValueError にする
    def test_run_non_numeric_raises_value_error(self):
        for bad in ("50", None, [50.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"percent": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([50.0])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda percent: "低"):
            out = wire.run({"percent": 1.0})
        self.assertEqual(out, {"result": "低"})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"percent": 42.0, "extra": "x"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_gpu_percent_check_op")


if __name__ == "__main__":
    unittest.main()
