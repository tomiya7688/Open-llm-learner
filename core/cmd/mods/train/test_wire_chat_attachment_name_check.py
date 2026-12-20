# wire_chat_attachment_name_check の試験（unittest）。正常系、必須キー欠落、型違い、params の型違い、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_attachment_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正常な名前で ok が True になることを確かめる","255 文字を超える名前と空の名前で ok が False になることを確かめる","必須キーが無い時に ValueError になることを確かめる","型が違う時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる","params を省略した時に ValueError になることを確かめる（name が必須のため）","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_chat_attachment_name_check as wire


class TestWireChatAttachmentNameCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 空でなく 255 文字以下の名前は ok になる
    def test_run_returns_ok_for_valid_name(self):
        result = wire.run({"name": "report.pdf"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 境界値の 255 文字は ok になる
    def test_run_accepts_exactly_255_chars(self):
        result = wire.run({"name": "a" * 255})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 正常系: 空の名前は ok が False で、problems に一件入る
    def test_run_reports_problem_for_empty_name(self):
        result = wire.run({"name": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 正常系: 256 文字の名前は ok が False で、problems に一件入る
    def test_run_reports_problem_for_too_long_name(self):
        result = wire.run({"name": "a" * 256})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 省略時は空の dict とみなすため、必須キー欠落として ValueError になる
    def test_run_omitted_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（str でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (None, 1, True, b"abc", ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["name"])

    # params を変更しないことを確かめる
    def test_run_does_not_modify_params(self):
        params = {"name": "report.pdf", "extra": 1}
        before = dict(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_attachment_name_check_op")


if __name__ == "__main__":
    unittest.main()
