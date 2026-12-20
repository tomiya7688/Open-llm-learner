# wire_chat_edit_state_check の試験（unittest）。正常系、範囲外、必須キー欠落、型違い、params の型違い、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_edit_state_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["none・editing・saved の正常な値で ok になることを確かめる","範囲外の値で ok が False になり problems が一件入ることを確かめる","必須キーが無い時に ValueError になることを確かめる","str でない値の時に ValueError になることを確かめる","params が dict でない時に TypeError になることを確かめる","params が変更されないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_chat_edit_state_check as wire


class TestWireChatEditStateCheck(unittest.TestCase):
    # {"責務":"run の正常系、範囲外、異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 既定の三種類（none・editing・saved）はどれも ok になる
    def test_run_returns_ok_for_known_states(self):
        for state in ("none", "editing", "saved"):
            with self.subTest(state=state):
                result = wire.run({"state": state})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 既定以外の文字列は ok が False で、problems に一件入る
    def test_run_reports_problem_for_unknown_state(self):
        for state in ("", "draft", "Editing", "saved "):
            with self.subTest(state=state):
                result = wire.run({"state": state})
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 戻り値は常に dict で、{"result": ...} に包まれない
    def test_run_result_is_plain_dict(self):
        result = wire.run({"state": "none"})
        self.assertIsInstance(result, dict)
        self.assertNotIn("result", result)

    # 必須キー（state）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 省略された params は空の dict として扱われ、state の欠落で ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（str でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (None, 1, b"saved", ["saved"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"state": bad})

    # params が dict 以外の時は TypeError にする
    def test_run_non_dict_params_raises_type_error(self):
        for bad in (["state"], "state", None, 1):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    wire.run(bad)

    # params は変更されない（キーの追加や削除が無い）
    def test_run_does_not_modify_params(self):
        params = {"state": "editing", "extra": 1}
        before = dict(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_edit_state_check_op")


if __name__ == "__main__":
    unittest.main()
