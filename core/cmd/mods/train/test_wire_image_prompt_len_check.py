# wire_image_prompt_len_check の試験（unittest）。正常系（ok・境界）、問題あり（空・空白のみ・長すぎる）、必須キー欠落、型違い（bool を含む）、範囲外（max_len が 1 未満）、params の型違い、非 dict の結果の包み、params が変更されないこと、余分なキーの無視、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_image_prompt_len_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["問題が無い指示文で ok が True になることを確かめる","上限ちょうどの文字数は ok になることを確かめる","空・空白のみの指示が「指示が空」になることを確かめる","上限を超える指示が「指示が長すぎる」になることを確かめる","必須キー（prompt・max_len）が無い時に ValueError になることを確かめる","型が違う時（prompt が str でない、max_len が bool・float・str）に ValueError になることを確かめる","max_len が 1 未満の時に neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","省略時は空の dict とみなされ、必須キー欠落の ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","余分なキーが無視されることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_image_prompt_len_check as wire


class TestWireImagePromptLenCheck(unittest.TestCase):
    # {"責務":"run の正常系・問題あり・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 空でなく上限以下の指示は ok が True で problems が空になる
    def test_run_ok_for_valid_prompt(self):
        result = wire.run({"prompt": "猫の絵", "max_len": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 文字数が上限ちょうどの指示は ok になる
    def test_run_ok_at_exact_max_len(self):
        result = wire.run({"prompt": "abcde", "max_len": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 問題あり: 空文字の指示は「指示が空」になる
    def test_run_empty_prompt_reports_empty(self):
        result = wire.run({"prompt": "", "max_len": 10})
        self.assertEqual(result, {"ok": False, "problems": ["指示が空"]})

    # 問題あり: 空白のみの指示も「指示が空」になる
    def test_run_whitespace_only_prompt_reports_empty(self):
        result = wire.run({"prompt": " \t\n ", "max_len": 10})
        self.assertEqual(result, {"ok": False, "problems": ["指示が空"]})

    # 問題あり: 上限を 1 文字超えた指示は「指示が長すぎる」になる
    def test_run_too_long_prompt_reports_too_long(self):
        result = wire.run({"prompt": "abcdef", "max_len": 5})
        self.assertEqual(result, {"ok": False, "problems": ["指示が長すぎる"]})

    # 必須キー（prompt）が無い時は ValueError にする
    def test_run_missing_prompt_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"max_len": 5})

    # 必須キー（max_len）が無い時は ValueError にする
    def test_run_missing_max_len_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"prompt": "abc"})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（prompt が str でない）は ValueError にする
    def test_run_non_str_prompt_raises_value_error(self):
        for bad in (1, None, ["a"], b"abc"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"prompt": bad, "max_len": 5})

    # 型が違う時（max_len が int でない、bool を含む）は ValueError にする
    def test_run_non_int_max_len_raises_value_error(self):
        for bad in (True, False, 5.0, "5", None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"prompt": "abc", "max_len": bad})

    # 範囲外: max_len が 1 未満の時は neo 側の ValueError がそのまま出る
    def test_run_max_len_below_one_raises_value_error(self):
        for bad in (0, -1):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"prompt": "abc", "max_len": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"prompt": "abc", "max_len": 5}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda prompt, max_len: True):
            out = wire.run({"prompt": "abc", "max_len": 5})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"prompt": "abcdef", "max_len": 5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 余分なキーは無視され、関数の引数に使われない
    def test_run_ignores_extra_keys(self):
        result = wire.run({"prompt": "abc", "max_len": 5, "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_image_prompt_len_check_op")


if __name__ == "__main__":
    unittest.main()
