# wire_prompt_template_check の試験（unittest）。正常系（{input} あり）、範囲外（{input} なし・空文字・波括弧の空白違い）、境界（{input} が複数）、必須キー欠落、型違い（str でない値）、params の型違い（省略・list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_prompt_template_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["{input} があれば ok が True で problems が空になることを確かめる","{input} が無ければ ok が False で problems に一件入ることを確かめる","空文字や波括弧の空白違いは {input} が無い扱いになることを確かめる","{input} が複数あっても合格になることを確かめる","template が無い時に ValueError になることを確かめる","template が str でない時（int・None・list・bool）に ValueError になることを確かめる","余分なキーは無視されることを確かめる","params を省略・list・None にした時の挙動を確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_prompt_template_check as wire


class TestWirePromptTemplateCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: {input} が含まれるテンプレートは ok が True で problems が空
    def test_run_ok_when_input_placeholder_exists(self):
        result = wire.run({"template": "要約してください: {input}"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: {input} が無いテンプレートは ok が False で「{input} がない」を一件返す
    def test_run_reports_problem_when_placeholder_missing(self):
        result = wire.run({"template": "要約してください"})
        self.assertEqual(result, {"ok": False, "problems": ["{input} がない"]})

    # 境界: {input} が複数回あっても合格になる
    def test_run_ok_when_placeholder_appears_multiple_times(self):
        result = wire.run({"template": "{input} と {input}"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 空文字のテンプレートは {input} が無いので不合格
    def test_run_empty_template_is_not_ok(self):
        result = wire.run({"template": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["{input} がない"])

    # 範囲外: 波括弧の空白違い（{ input }）や別名（{text}）は {input} ではないので不合格
    def test_run_placeholder_variants_are_not_ok(self):
        for bad in ("{ input }", "{text}", "input"):
            with self.subTest(bad=bad):
                result = wire.run({"template": bad})
                self.assertFalse(result["ok"])

    # 必須キー（template）が無い時は ValueError にする
    def test_run_missing_template_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "{input}"})

    # 省略: params を省略すると空の dict とみなされ、template が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（str でない）は ValueError にする
    def test_run_non_str_template_raises_value_error(self):
        for bad in (1, 1.5, None, ["{input}"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"template": bad})

    # 余分なキーは無視され、template だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"template": "{input}", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["{input}"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda template: True):
            out = wire.run({"template": "{input}"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"template": "{input}"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_prompt_template_check_op")


if __name__ == "__main__":
    unittest.main()
