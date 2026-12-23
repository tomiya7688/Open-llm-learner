# wire_locale_check の試験（unittest）。正常系（ja・en）、大文字違い・対応外・空文字の問題検出、params の省略・型違い、必須キー欠落、locale の型違い（None・数値・bool）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_locale_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["ja と en で ok が True、problems が空になることを確かめる","大文字違い（JA）は小文字を案内する問題として返ることを確かめる","対応外（fr・空文字）は問題として返ることを確かめる","params を省略すると必須キー欠落で ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","locale が無い時、None・数値・bool の時に ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","余分なキーがあっても locale だけを使うことを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_locale_check as wire


class TestWireLocaleCheck(unittest.TestCase):
    # {"責務":"run の正常系・問題検出・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: ja は対応言語なので ok が True で problems は空になる
    def test_run_accepts_ja(self):
        result = wire.run({"locale": "ja"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: en は対応言語なので ok が True で problems は空になる
    def test_run_accepts_en(self):
        result = wire.run({"locale": "en"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 大文字違い（JA）は小文字での指定を案内する問題として返る
    def test_run_uppercase_reports_lowercase_hint(self):
        result = wire.run({"locale": "JA"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["言語コードは小文字で指定してください（例: ja）"])

    # 範囲外: 対応していない言語（fr）は対応言語の案内を問題として返る
    def test_run_unsupported_locale_reports_problem(self):
        result = wire.run({"locale": "fr"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("ja", result["problems"][0])

    # 境界: 空文字は対応言語ではないので問題として返る（例外にはしない）
    def test_run_empty_locale_reports_problem(self):
        result = wire.run({"locale": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 省略: params を省略すると空の dict とみなされ、locale が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（locale）が無い時は ValueError にする
    def test_run_missing_locale_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "ja"})

    # 型が違う時（locale が str でない）は ValueError にする（None・数値・リストを含む）
    def test_run_non_str_locale_raises_value_error(self):
        for bad in (None, 1, 1.5, ["ja"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"locale": bad})

    # 型が違う時（bool は int の型違いとして扱い、str でもないので）ValueError にする
    def test_run_bool_locale_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"locale": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["ja"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda locale: True):
            out = wire.run({"locale": "ja"})
        self.assertEqual(out, {"result": True})

    # 余分なキーがあっても locale だけを使い、結果は同じになる
    def test_run_ignores_extra_keys(self):
        result = wire.run({"locale": "en", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"locale": "JA"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_locale_check_op")


if __name__ == "__main__":
    unittest.main()
