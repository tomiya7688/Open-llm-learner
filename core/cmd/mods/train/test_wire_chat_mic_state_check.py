# wire_chat_mic_state_check の試験（unittest）。正常系（off・listening・muted）、範囲外（未知の状態・空文字・大文字）、必須キー欠落、型違い、params の型違い、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_mic_state_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["使える 3 つの状態で ok になり problems が空になることを確かめる","未知の状態・空文字・大文字で ok が False になり problems に一件入ることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest

import wire_chat_mic_state_check as wire


class TestWireChatMicStateCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 使える 3 つの状態はそれぞれ ok になり、problems は空になる
    def test_run_returns_ok_for_valid_states(self):
        for state in ("off", "listening", "muted"):
            with self.subTest(state=state):
                result = wire.run({"state": state})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 未知の状態は ok が False で、problems に一件入る
    def test_run_reports_problem_for_unknown_state(self):
        result = wire.run({"state": "on"})
        self.assertEqual(result["ok"], False)
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 空文字と大文字の状態も使えない値として ok が False になる
    def test_run_reports_problem_for_empty_or_uppercase_state(self):
        for bad in ("", "OFF", "Listening", " muted"):
            with self.subTest(bad=bad):
                result = wire.run({"state": bad})
                self.assertEqual(result["ok"], False)
                self.assertEqual(len(result["problems"]), 1)

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（state）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、state が無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"mic": "off"})

    # 型が違う時（str でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (None, 1, b"off", ["off"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"state": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["state"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"state": "on"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_mic_state_check_op")


if __name__ == "__main__":
    unittest.main()
