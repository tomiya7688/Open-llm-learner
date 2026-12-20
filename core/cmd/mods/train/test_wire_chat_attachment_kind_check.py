# wire_chat_attachment_kind_check の試験（unittest）。正常系、未対応の種類、必須キー欠落、型違い、params の型違い、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_attachment_kind_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["対応する種類（image・text・audio）で ok になることを確かめる","未対応の種類で ok が False になり problems に一件入ることを確かめる","必須キー（kind）が無い時に ValueError になることを確かめる","型が違う時（str でない値）に ValueError になることを確かめる","params が省略された時と list の時を確かめる","params が変更されないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_chat_attachment_kind_check as wire


class TestWireChatAttachmentKindCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 対応する種類（image・text・audio）は ok になり、problems は空になる
    def test_run_returns_ok_for_supported_kinds(self):
        for kind in ("image", "text", "audio"):
            with self.subTest(kind=kind):
                result = wire.run({"kind": kind})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 未対応の種類は ok が False で、problems に一件入る
    def test_run_reports_problem_for_unsupported_kind(self):
        result = wire.run({"kind": "video"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 正常系: 大文字や空文字など、対応しない文字列も ok が False になる
    def test_run_reports_problem_for_case_and_empty_variants(self):
        for kind in ("IMAGE", "Text", ""):
            with self.subTest(kind=kind):
                result = wire.run({"kind": kind})
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 必須キー（kind）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 型が違う時（str でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (None, 1, b"text", ["text"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"kind": bad})

    # 省略された時は空の dict とみなすため、必須キー欠落で ValueError になる
    def test_run_omitted_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["image"])

    # params は変更されない（呼び出し前後で同じ内容である）
    def test_run_does_not_modify_params(self):
        params = {"kind": "audio"}
        wire.run(params)
        self.assertEqual(params, {"kind": "audio"})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_attachment_kind_check_op")


if __name__ == "__main__":
    unittest.main()
