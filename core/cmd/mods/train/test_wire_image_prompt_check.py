# wire_image_prompt_check の試験（unittest）。正常系（問題なし）、範囲外（空・長すぎ・境界の字数）、必須キー欠落、型違い（str 以外・bool）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_image_prompt_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["問題が無い説明文で ok が True になることを確かめる","空の説明文で「説明が空」の問題になることを確かめる","1000 字ちょうどは ok、1001 字は「説明が長すぎる」になることを確かめる","prompt キーが無い時に ValueError になることを確かめる","prompt が str でない時（数値・None・bool・list）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_image_prompt_check as wire


class TestWireImagePromptCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 問題のない説明文なら ok が True で problems は空
    def test_run_returns_ok_for_valid_prompt(self):
        result = wire.run({"prompt": "赤い屋根の家"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 空の説明文は「説明が空」の問題になる
    def test_run_empty_prompt_reports_empty(self):
        result = wire.run({"prompt": ""})
        self.assertEqual(result, {"ok": False, "problems": ["説明が空"]})

    # 境界: 1000 字ちょうどは上限内なので ok が True
    def test_run_accepts_exactly_max_length(self):
        result = wire.run({"prompt": "a" * 1000})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 1001 字は「説明が長すぎる」の問題になる
    def test_run_reports_too_long_prompt(self):
        result = wire.run({"prompt": "a" * 1001})
        self.assertEqual(result, {"ok": False, "problems": ["説明が長すぎる"]})

    # 省略: params を省略すると空の dict とみなされ、prompt が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（prompt）が無い時は ValueError にする
    def test_run_missing_prompt_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "x"})

    # 型が違う時（str 以外）は ValueError にする
    def test_run_non_str_prompt_raises_value_error(self):
        for bad in (1, 1.5, None, ["a"], {"k": "v"}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"prompt": bad})

    # 型が違う時（bool）は str ではないので ValueError にする
    def test_run_bool_prompt_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"prompt": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["赤い屋根の家"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda prompt: True):
            out = wire.run({"prompt": "x"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"prompt": "a" * 1001}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_image_prompt_check_op")


if __name__ == "__main__":
    unittest.main()
