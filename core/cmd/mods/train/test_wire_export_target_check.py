# wire_export_target_check の試験（unittest）。対応済みの 4 種類（正常系）、未対応の値（範囲外）、大文字や前後の空白（境界）、必須キー欠落、型違い（bool を含む）、params の型違い（list・None）、省略時の既定値、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_export_target_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["対応済みの 4 種類がそれぞれ ok になることを確かめる","未対応の値が ok False と problems の一件になることを確かめる","大文字や前後の空白は完全一致しないため未対応になることを確かめる","必須キー（target）が無い時に ValueError になることを確かめる","型が違う時（int・bool・None・list）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","省略時は空の dict とみなされ target が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_export_target_check as wire


class TestWireExportTargetCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 対応済みの 4 種類はそれぞれ ok が True で problems が空になる
    def test_run_accepts_each_supported_target(self):
        for target in ("ollama", "openai", "gguf", "strata"):
            with self.subTest(target=target):
                result = wire.run({"target": target})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 未対応の値は ok が False で問題が一件の一覧になる
    def test_run_rejects_unknown_target(self):
        result = wire.run({"target": "pytorch"})
        self.assertEqual(result, {"ok": False, "problems": ["未対応の書き出し先"]})

    # 境界: 大文字や前後の空白は完全一致しないため未対応になる
    def test_run_is_case_and_space_sensitive(self):
        for bad in ("OLLAMA", "Gguf", " openai", "strata "):
            with self.subTest(bad=bad):
                result = wire.run({"target": bad})
                self.assertFalse(result["ok"])

    # 境界: 空文字は未対応として扱い、例外にはしない
    def test_run_empty_string_is_unsupported_not_error(self):
        result = wire.run({"target": ""})
        self.assertEqual(result, {"ok": False, "problems": ["未対応の書き出し先"]})

    # 省略: params を省略すると空の dict とみなされ、target が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（target）が無い時は ValueError にする
    def test_run_missing_target_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "ollama"})

    # 型が違う時（target が str でない）は ValueError にする
    def test_run_non_str_target_raises_value_error(self):
        for bad in (1, 1.5, None, ["ollama"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"target": bad})

    # 型が違う時（bool は str の型違いとして扱う）は ValueError にする
    def test_run_bool_target_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"target": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["ollama"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda target: True):
            out = wire.run({"target": "ollama"})
        self.assertEqual(out, {"result": True})

    # 余分なキーは無視され、必須の target だけで結果が決まる
    def test_run_ignores_extra_keys(self):
        result = wire.run({"target": "gguf", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"target": "pytorch"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_export_target_check_op")


if __name__ == "__main__":
    unittest.main()
