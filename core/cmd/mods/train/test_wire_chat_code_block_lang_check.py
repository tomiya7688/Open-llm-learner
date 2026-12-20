# wire_chat_code_block_lang_check の試験（unittest）。正常系・範囲外・必須キー欠落・型違い・非 dict の各場合と、OP_NAME・params 非変更を確かめる。
# {"責務":{"module":"wire_chat_code_block_lang_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正常な言語名で ok になることを確かめる","範囲外（空・33 文字・使えない文字）で problems が入ることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時に ValueError になることを確かめる","params が dict でない時に TypeError になることを確かめる","params が変更されないことと OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_chat_code_block_lang_check as wire


class TestWireChatCodeBlockLangCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 英数字だけの言語名は ok になる
    def test_run_returns_ok_for_plain_lang(self):
        result = wire.run({"lang": "python"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: + # - _ を含む言語名は ok になる
    def test_run_allows_symbols_in_lang(self):
        for lang in ("c++", "c#", "f-sharp_1"):
            with self.subTest(lang=lang):
                self.assertEqual(wire.run({"lang": lang}), {"ok": True, "problems": []})

    # 範囲内の境界: 32 文字ちょうどは ok になる
    def test_run_accepts_32_chars_boundary(self):
        result = wire.run({"lang": "a" * 32})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 空の言語名は ok が False で、problems に一件入る
    def test_run_reports_problem_for_empty_lang(self):
        result = wire.run({"lang": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 33 文字は ok が False で、problems に一件入る
    def test_run_reports_problem_for_33_chars(self):
        result = wire.run({"lang": "a" * 33})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 使えない文字（空白・記号・非 ASCII）は ok が False で、problems に一件入る
    def test_run_reports_problem_for_invalid_chars(self):
        for lang in ("c ++", "py/thon", "日本語"):
            with self.subTest(lang=lang):
                result = wire.run({"lang": lang})
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 必須キー（lang）が無い時は ValueError にする（省略を含む）
    def test_run_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（str でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (None, 1, b"abc", ["python"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"lang": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["lang"])

    # params が dict 以外（None や str）の時も TypeError にする
    def test_run_non_dict_params_raises_type_error(self):
        for bad in (None, "python"):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    wire.run(bad)

    # params は変更されない
    def test_run_does_not_mutate_params(self):
        params = {"lang": "python", "extra": 1}
        wire.run(params)
        self.assertEqual(params, {"lang": "python", "extra": 1})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_code_block_lang_check_op")


if __name__ == "__main__":
    unittest.main()
