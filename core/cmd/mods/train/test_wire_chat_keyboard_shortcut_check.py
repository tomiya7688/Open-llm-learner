# wire_chat_keyboard_shortcut_check の試験（unittest）。正常系、範囲外（空文字・33文字以上）、必須キー欠落、型違い、params の型違い、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_keyboard_shortcut_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["1〜32文字の文字列で ok になることを確かめる","32文字ちょうどは ok、33文字は ok が False で problems に一件入ることを確かめる","空文字で ok が False になり problems に一件入ることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest

import wire_chat_keyboard_shortcut_check as wire


class TestWireChatKeyboardShortcutCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 短い文字列（Ctrl+K など）は ok になり、problems は空になる
    def test_run_returns_ok_for_normal_shortcut(self):
        result = wire.run({"shortcut": "Ctrl+K"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 文字数の上限ちょうど（32文字）は ok になる
    def test_run_returns_ok_at_max_length(self):
        result = wire.run({"shortcut": "a" * 32})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 33文字は上限を超えるので ok が False で、problems に一件入る
    def test_run_reports_problem_over_max_length(self):
        result = wire.run({"shortcut": "a" * 33})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("33 文字", result["problems"][0])

    # 範囲外: 空文字は ok が False になり、problems に「空」の理由が一件入る
    def test_run_reports_problem_for_empty_string(self):
        result = wire.run({"shortcut": ""})
        self.assertEqual(result, {"ok": False, "problems": ["ショートカットが空です"]})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（shortcut）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、shortcut が無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"key": "Ctrl+K"})

    # 型が違う時（str でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (None, 1, b"Ctrl+K", ["Ctrl+K"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"shortcut": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["shortcut"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"shortcut": "a" * 40}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_keyboard_shortcut_check_op")


if __name__ == "__main__":
    unittest.main()
