# wire_chat_copy_format_check の試験（unittest）。正常系、範囲外、必須キー欠落、型違い、params の型違い、非 dict の戻り値、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_copy_format_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["許される形式で ok になることを確かめる","許されない値は例外にせず ok が False になることを確かめる","必須キーが無い時に ValueError になることを確かめる","型が違う時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる","戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest
from unittest import mock

import wire_chat_copy_format_check as wire


class TestWireChatCopyFormatCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、戻り値の包み方、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 許される形式（plain・markdown・code）は ok が True で problems は空
    def test_run_returns_ok_for_allowed_formats(self):
        for fmt in ("plain", "markdown", "code"):
            with self.subTest(fmt=fmt):
                self.assertEqual(wire.run({"fmt": fmt}), {"ok": True, "problems": []})

    # 範囲外: 許されない文字列は例外にせず、ok が False で problems に一件入る
    def test_run_reports_problem_for_out_of_range_format(self):
        result = wire.run({"fmt": "html"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 大文字小文字は区別するので、PLAIN は問題になる
    def test_run_is_case_sensitive(self):
        result = wire.run({"fmt": "PLAIN"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 空文字も許されない値として問題になる
    def test_run_reports_problem_for_empty_format(self):
        result = wire.run({"fmt": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 必須キー（fmt）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 型が違う時（str でない値）は ValueError にする。bool は int の一種なので別に確かめる
    def test_run_wrong_type_raises_value_error(self):
        for bad in (None, 1, True, b"plain", ["plain"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"fmt": bad})

    # params が省略された時は空の dict として扱い、必須キー欠落の ValueError になる
    def test_run_without_params_treats_as_empty_dict(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が dict でない時（list・str・None）は TypeError にする
    def test_run_non_dict_params_raises_type_error(self):
        for bad in (["fmt"], "plain", None):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    wire.run(bad)

    # params は変更しない: 渡した dict の中身は run の前後で同じ
    def test_run_does_not_modify_params(self):
        params = {"fmt": "plain"}
        wire.run(params)
        self.assertEqual(params, {"fmt": "plain"})

    # 戻り値が dict でない時は {"result": 値} に包む
    def test_run_wraps_non_dict_result(self):
        # 署名を保つため、本物と同じ引数名（fmt）の関数に差し替える
        with mock.patch.object(wire, "_TARGET", lambda fmt: "raw"):
            self.assertEqual(wire.run({"fmt": "plain"}), {"result": "raw"})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_copy_format_check_op")


if __name__ == "__main__":
    unittest.main()
