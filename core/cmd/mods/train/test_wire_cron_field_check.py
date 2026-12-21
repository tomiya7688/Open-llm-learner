# wire_cron_field_check の試験（unittest）。正常系（5 項目・前後や連続の空白）、範囲外（4 項目・6 項目・空文字）、必須キー欠落、型違い（数値・None・bool・list）、params の型違い（list・None）、非 dict の結果の包み、extra キーの無視、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_cron_field_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["5 項目の式で ok が True と空の problems になることを確かめる","前後や連続の空白があっても項目数で判定されることを確かめる","4 項目・6 項目・空文字で ok が False と一件の問題になることを確かめる","expression が無い時、params を省略した時に ValueError になることを確かめる","expression が str でない時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","余分なキーがあっても無視されることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_cron_field_check as wire


class TestWireCronFieldCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 5 項目の式なら ok が True で problems が空になる
    def test_run_returns_ok_for_five_fields(self):
        result = wire.run({"expression": "0 9 * * 1"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 前後や連続した空白は区切りとして無視され、5 項目と判定される
    def test_run_ignores_extra_whitespace(self):
        result = wire.run({"expression": "  0   9 *  * 1  "})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 4 項目なら ok が False になり、項目数の問題が一件つく
    def test_run_reports_four_fields(self):
        result = wire.run({"expression": "0 9 * *"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("4 項目", result["problems"][0])

    # 範囲外: 6 項目なら ok が False になり、項目数の問題が一件つく
    def test_run_reports_six_fields(self):
        result = wire.run({"expression": "0 9 * * 1 2026"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("6 項目", result["problems"][0])

    # 境界: 空文字や空白だけの式は 0 項目として問題になる
    def test_run_empty_expression_is_reported(self):
        for bad in ("", "   "):
            with self.subTest(bad=bad):
                result = wire.run({"expression": bad})
                self.assertFalse(result["ok"])
                self.assertIn("0 項目", result["problems"][0])

    # 省略: params を省略すると空の dict とみなされ、expression が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（expression）が無い時は ValueError にする
    def test_run_missing_expression_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "0 9 * * 1"})

    # 型が違う時（str でない）は ValueError にする（数値・None・list・bool）
    def test_run_non_str_expression_raises_value_error(self):
        for bad in (5, None, ["0", "9", "*", "*", "1"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"expression": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["0 9 * * 1"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda expression: True):
            out = wire.run({"expression": "0 9 * * 1"})
        self.assertEqual(out, {"result": True})

    # 余分なキーは関数の引数に無いので無視され、結果は通常どおりになる
    def test_run_ignores_extra_keys(self):
        result = wire.run({"expression": "0 9 * * 1", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"expression": "0 9 * *"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_cron_field_check_op")


if __name__ == "__main__":
    unittest.main()
