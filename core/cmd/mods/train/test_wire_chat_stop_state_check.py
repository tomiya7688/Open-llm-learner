# wire_chat_stop_state_check の試験（unittest）。正常系（idle・running・stopping）、範囲外（仕様外の文字列・空文字・大文字違い）、必須キー欠落、型違い（int・None・list・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_stop_state_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["仕様内の三つの状態で ok になることを確かめる","仕様外の文字列で ok が False になり problems に一件入ることを確かめる","空文字と大文字違いは仕様外として problems に入ることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool・int・None・list を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_chat_stop_state_check as wire


class TestWireChatStopStateCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: idle は仕様内なので ok になり、problems は空になる
    def test_run_returns_ok_for_idle(self):
        result = wire.run({"state": "idle"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: running は仕様内なので ok になる
    def test_run_returns_ok_for_running(self):
        result = wire.run({"state": "running"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: stopping は仕様内なので ok になる
    def test_run_returns_ok_for_stopping(self):
        result = wire.run({"state": "stopping"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 仕様外の文字列は ok が False になり、問題が一件入る
    def test_run_reports_problem_for_unknown_state(self):
        result = wire.run({"state": "paused"})
        self.assertEqual(
            result,
            {"ok": False, "problems": ["生成の状態は idle・running・stopping のどれかにしてください"]},
        )

    # 範囲外: 空文字は仕様外なので問題として集める（例外にはしない）
    def test_run_reports_problem_for_empty_string(self):
        result = wire.run({"state": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 大文字違いの値は仕様外として扱う
    def test_run_reports_problem_for_case_mismatch(self):
        result = wire.run({"state": "IDLE"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（state）が無い時は ValueError にする
    def test_run_missing_state_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"status": "idle"})

    # 型が違う時（str でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (1, None, ["idle"], 1.5):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"state": bad})

    # bool は str ではないので、型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"state": True})
        with self.assertRaises(ValueError):
            wire.run({"state": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["idle"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda state: True):
            result = wire.run({"state": "idle"})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"state": "paused"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_stop_state_check_op")


if __name__ == "__main__":
    unittest.main()
