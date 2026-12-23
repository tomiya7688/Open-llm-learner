# wire_train_precision_check の試験（unittest）。正常系（fp32・fp16・bf16）、範囲外の値（問題として返る）、空文字、必須キー欠落、型違い（int・bool・None）、params の型違い（list・None）、省略時、余分なキーの無視、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_train_precision_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["対応する精度（fp32・fp16・bf16）で ok が True と空の problems になることを確かめる","対応しない値で ok が False と問題の一覧になることを確かめる","空文字や大文字の値も対応しない値として問題になることを確かめる","必須キー（precision）が無い時に ValueError になることを確かめる","型が違う時（int・bool・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると precision 欠落の ValueError になることを確かめる","余分なキーが無視されることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_train_precision_check as wire


class TestWireTrainPrecisionCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: fp32 は対応する値なので ok が True、問題の一覧は空になる
    def test_run_accepts_fp32(self):
        result = wire.run({"precision": "fp32"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: fp16 は対応する値なので ok が True になる
    def test_run_accepts_fp16(self):
        result = wire.run({"precision": "fp16"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: bf16 は対応する値なので ok が True になる
    def test_run_accepts_bf16(self):
        result = wire.run({"precision": "bf16"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 対応しない値（fp8）は例外にせず、問題を一件含む結果で ok が False になる
    def test_run_unsupported_value_reports_problem(self):
        result = wire.run({"precision": "fp8"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 空文字は対応しない値として問題になる
    def test_run_empty_string_reports_problem(self):
        result = wire.run({"precision": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 大文字の FP32 は対応しない表記として問題になる（完全一致で比べる）
    def test_run_uppercase_value_reports_problem(self):
        result = wire.run({"precision": "FP32"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 必須キー（precision）が無い時は ValueError にする
    def test_run_missing_precision_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "fp32"})

    # 省略: params を省略すると空の dict とみなされ、precision が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（precision が str でない）は ValueError にする（int・bool・None）
    def test_run_non_str_precision_raises_value_error(self):
        for bad in (16, True, None, 1.5):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"precision": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["fp32"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 余分なキーは無視され、precision だけで結果が決まる
    def test_run_ignores_extra_keys(self):
        result = wire.run({"precision": "bf16", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda precision: True):
            out = wire.run({"precision": "fp32"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"precision": "fp8", "extra": [1]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_train_precision_check_op")


if __name__ == "__main__":
    unittest.main()
