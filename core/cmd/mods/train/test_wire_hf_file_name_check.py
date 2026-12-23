# wire_hf_file_name_check の試験（unittest）。正常系（安全な名前・問題あり）、境界（空文字・末尾改行）、範囲外（「..」・記号・空白）、省略と必須キー欠落、型違い（name が str でない・bool）、params の型違い、非 dict の結果の包み、余分なキーの無視、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_hf_file_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["安全な名前で ok が True と空の problems になることを確かめる","不正な文字を含む名前で ok が False になることを確かめる","「..」を含む名前で問題が記録されることを確かめる","空文字と末尾改行で ok が False になることを確かめる","params を省略すると name が無いので ValueError になることを確かめる","必須キー（name）が無い時に ValueError になることを確かめる","型が違う時（name が str でない、bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","余分なキーが無視されることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_hf_file_name_check as wire


class TestWireHfFileNameCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 英数字と . _ - だけの名前は ok が True で problems が空になる
    def test_run_safe_name_is_ok(self):
        result = wire.run({"name": "model-00001_of_00002.safetensors"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 「/」を含む名前は文字種の問題として ok が False になる
    def test_run_slash_in_name_is_not_ok(self):
        result = wire.run({"name": "dir/model.bin"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["ファイル名に使えない文字が含まれています"])

    # 範囲外: 「..」を含む名前は「..」の問題も記録される
    def test_run_double_dot_is_reported(self):
        result = wire.run({"name": "a..b.bin"})
        self.assertFalse(result["ok"])
        self.assertIn("ファイル名に「..」を含めることはできません", result["problems"])

    # 範囲外: 空白や日本語を含む名前は文字種の問題になる
    def test_run_space_and_japanese_are_not_ok(self):
        for bad in ("my model.bin", "モデル.bin"):
            with self.subTest(bad=bad):
                result = wire.run({"name": bad})
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 境界: 空文字は fullmatch が通らないので ok が False になる
    def test_run_empty_name_is_not_ok(self):
        result = wire.run({"name": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["ファイル名に使えない文字が含まれています"])

    # 境界: 末尾の改行は fullmatch で通らず ok が False になる
    def test_run_trailing_newline_is_not_ok(self):
        result = wire.run({"name": "model.bin\n"})
        self.assertFalse(result["ok"])

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "model.bin"})

    # 型が違う時（name が str でない）は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (1, None, b"model.bin", ["model.bin"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # 型が違う時（bool）は str の型違いとして ValueError にする
    def test_run_bool_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"name": True})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["model.bin"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: True):
            out = wire.run({"name": "model.bin"})
        self.assertEqual(out, {"result": True})

    # 余分なキーは関数の引数に無いので無視され、結果は変わらない
    def test_run_ignores_extra_keys(self):
        result = wire.run({"name": "model.bin", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "a..b/c"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_hf_file_name_check_op")


if __name__ == "__main__":
    unittest.main()
