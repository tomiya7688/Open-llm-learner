# wire_chat_edit_check の試験（unittest）。正常系、範囲外、必須キー欠落、型違い、params の型違い、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_edit_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正常な編集で ok が True になることを確かめる","範囲外（空・変更なし）で problems に入ることを確かめる","必須キーが無い時に ValueError になることを確かめる","型が違う時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_chat_edit_check as wire


class TestWireChatEditCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 空でなく元と違う編集は ok になる
    def test_run_returns_ok_for_valid_edit(self):
        result = wire.run({"original": "こんにちは", "edited": "こんばんは"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 編集後が空白だけなら「空の発言」が problems に入る
    def test_run_reports_empty_edit(self):
        result = wire.run({"original": "abc", "edited": "   "})
        self.assertFalse(result["ok"])
        self.assertIn("空の発言", result["problems"])

    # 範囲外: 編集後が元と同じなら「変更がない」が problems に入る
    def test_run_reports_unchanged_edit(self):
        result = wire.run({"original": "abc", "edited": "abc"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["変更がない"])

    # 範囲外: 空で、かつ元と同じ編集は問題が二件入る
    def test_run_reports_both_problems_for_empty_unchanged(self):
        result = wire.run({"original": "", "edited": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)

    # 必須キー（original・edited のどちらか）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})
        with self.assertRaises(ValueError):
            wire.run({"original": "abc"})
        with self.assertRaises(ValueError):
            wire.run({"edited": "abc"})

    # 型が違う時（str でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (None, 1, b"abc", ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"original": bad, "edited": "abc"})
                with self.assertRaises(ValueError):
                    wire.run({"original": "abc", "edited": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["original", "edited"])

    # params を省略した時は空の dict として扱い、必須キー欠落の ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # run は params を変更しない
    def test_run_does_not_mutate_params(self):
        params = {"original": "abc", "edited": "abd"}
        before = dict(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_edit_check_op")


if __name__ == "__main__":
    unittest.main()
