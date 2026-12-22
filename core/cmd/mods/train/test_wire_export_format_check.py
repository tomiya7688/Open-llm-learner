# wire_export_format_check の試験（unittest）。正常系（対応形式）、範囲外（未対応・大文字・前後の空白・空文字）、必須キー欠落、型違い、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_export_format_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["対応形式（gguf）の時に ok が True で problems が空になることを確かめる","未対応の形式の時に ok が False で一件の問題になることを確かめる","大文字・前後の空白・空文字を未対応として扱うことを確かめる","必須キー（fmt）が無い時に ValueError になることを確かめる","型が違う時（fmt が str でない）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると fmt が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_export_format_check as wire


class TestWireExportFormatCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 対応形式（gguf）なら ok が True で problems は空
    def test_run_accepts_allowed_format(self):
        result = wire.run({"fmt": "gguf"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 対応形式の全てが ok になる
    def test_run_accepts_every_allowed_format(self):
        for fmt in ("gguf", "safetensors", "json"):
            with self.subTest(fmt=fmt):
                self.assertTrue(wire.run({"fmt": fmt})["ok"])

    # 範囲外: 未対応の形式は ok が False で、対応形式の一覧を含む一件の問題になる
    def test_run_rejects_unknown_format_with_one_problem(self):
        result = wire.run({"fmt": "onnx"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("gguf, safetensors, json", result["problems"][0])

    # 範囲外: 大文字は完全一致の規則により未対応になる
    def test_run_is_case_sensitive(self):
        self.assertFalse(wire.run({"fmt": "GGUF"})["ok"])

    # 範囲外: 前後の空白は正規化せず未対応になる
    def test_run_does_not_strip_whitespace(self):
        self.assertFalse(wire.run({"fmt": " json"})["ok"])
        self.assertFalse(wire.run({"fmt": "json "})["ok"])

    # 境界: 空文字は未対応として問題になる
    def test_run_empty_string_is_rejected(self):
        result = wire.run({"fmt": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 必須キー（fmt）が無い時は ValueError にする
    def test_run_missing_fmt_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "gguf"})

    # 省略: params を省略すると空の dict とみなされ、fmt が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（fmt が str でない）は ValueError にする
    def test_run_non_str_fmt_raises_value_error(self):
        for bad in (1, 1.5, None, ["gguf"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"fmt": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["gguf"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda fmt: ["ok"]):
            out = wire.run({"fmt": "gguf"})
        self.assertEqual(out, {"result": ["ok"]})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"fmt": "onnx"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_export_format_check_op")


if __name__ == "__main__":
    unittest.main()
