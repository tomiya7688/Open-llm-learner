# wire_chat_import_format_check の試験（unittest）。正常系（md・txt・json）、範囲外（未対応形式・空文字）、必須キー欠落、型違い、params の型違い、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_import_format_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["md・txt・json で ok が True になり problems が空になることを確かめる","未対応の形式と空文字で ok が False になり problems に一件入ることを確かめる","必須キー（fmt）が無い時（省略を含む）に ValueError になることを確かめる","型が違う時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest

import wire_chat_import_format_check as wire


class TestWireChatImportFormatCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: md・txt・json は ok になり、problems は空になる
    def test_run_returns_ok_for_supported_formats(self):
        for fmt in ("md", "txt", "json"):
            with self.subTest(fmt=fmt):
                result = wire.run({"fmt": fmt})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 対応していない形式は ok が False で、problems に「取り込めない形式」が一件入る
    def test_run_reports_problem_for_unsupported_format(self):
        for fmt in ("pdf", "docx", "MD", " md", "yaml"):
            with self.subTest(fmt=fmt):
                result = wire.run({"fmt": fmt})
                self.assertEqual(result, {"ok": False, "problems": ["取り込めない形式"]})

    # 範囲外: 空文字も対応外の形式として ok が False になる
    def test_run_reports_problem_for_empty_string(self):
        result = wire.run({"fmt": ""})
        self.assertEqual(result, {"ok": False, "problems": ["取り込めない形式"]})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（fmt）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、fmt が無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"format": "md"})

    # 型が違う時（str でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (None, 1, b"md", ["md"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"fmt": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["fmt"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"fmt": "pdf"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_import_format_check_op")


if __name__ == "__main__":
    unittest.main()
