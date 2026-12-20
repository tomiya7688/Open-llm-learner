# wire_chat_export_name_check の試験（unittest）。正常系、範囲外（空白だけ・空文字・禁止文字）、必須キー欠落、型違い、params の型違い、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_export_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["禁止文字を含まない名前で ok になることを確かめる","空白だけ・空文字で「名前は空でない必要があります」が problems に入ることを確かめる","禁止文字を含む名前で「名前に使えない文字」が problems に入ることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest

import wire_chat_export_name_check as wire


class TestWireChatExportNameCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 禁止文字を含まない名前は ok になり、problems は空になる
    def test_run_returns_ok_for_valid_name(self):
        result = wire.run({"name": "chat_export_2026"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 日本語を含む名前も ok になる
    def test_run_returns_ok_for_japanese_name(self):
        result = wire.run({"name": "会話の書き出し"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 空白だけ（半角空白・タブ・改行）は「名前は空でない必要があります」が一件入り、ok は False になる
    def test_run_reports_problem_for_blank_name(self):
        for blank in ("   ", "\t", "\n", " \t\r\n "):
            with self.subTest(blank=blank):
                result = wire.run({"name": blank})
                self.assertEqual(
                    result,
                    {"ok": False, "problems": ["名前は空でない必要があります"]},
                )

    # 範囲外: 空文字も空の名前として ok が False になる
    def test_run_reports_problem_for_empty_string(self):
        result = wire.run({"name": ""})
        self.assertEqual(
            result,
            {"ok": False, "problems": ["名前は空でない必要があります"]},
        )

    # 範囲外: 禁止文字（/ \ : * ? " < > |）を含む名前は、見つかった文字を並べた一件が入る
    def test_run_reports_problem_for_forbidden_chars(self):
        result = wire.run({"name": "a/b:c*d"})
        self.assertEqual(
            result,
            {"ok": False, "problems": ["名前に使えない文字が含まれています: / : *"]},
        )

    # 範囲外: 禁止文字が一つずつ含まれる場合も、すべての禁止文字が問題として並ぶ
    def test_run_reports_each_forbidden_char_once(self):
        for ch in '/\\:*?"<>|':
            with self.subTest(ch=ch):
                result = wire.run({"name": "x" + ch + "y"})
                self.assertFalse(result["ok"])
                self.assertEqual(
                    result["problems"],
                    ["名前に使えない文字が含まれています: " + ch],
                )

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、name が無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"value": "abc"})

    # 型が違う時（str でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (None, 1, b"abc", ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["name"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "a/b"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_export_name_check_op")


if __name__ == "__main__":
    unittest.main()
