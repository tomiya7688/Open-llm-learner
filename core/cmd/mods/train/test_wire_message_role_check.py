# wire_message_role_check の試験（unittest）。正常系（許可された役割・問題あり）、境界（大文字・空白・空文字）、必須キー欠落、型違い（role が str でない、None を含む）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_message_role_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["許可された役割（system・user・assistant）で ok が True になることを確かめる","許可されない値で ok が False と問題の一覧になることを確かめる","大文字・前後の空白・空文字を正規化せず不正として扱うことを確かめる","必須キー（role）が無い時に ValueError になることを確かめる","型が違う時（role が str でない・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","省略時に空の dict として扱われ ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_message_role_check as wire


class TestWireMessageRoleCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 許可された役割 user は ok が True で problems が空の dict になる
    def test_run_user_is_ok(self):
        result = wire.run({"role": "user"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: system と assistant も許可される
    def test_run_system_and_assistant_are_ok(self):
        for role in ("system", "assistant"):
            with self.subTest(role=role):
                self.assertEqual(wire.run({"role": role}), {"ok": True, "problems": []})

    # 範囲外: 許可されない文字列は ok が False で問題の一件の一覧になる
    def test_run_unknown_role_returns_problem(self):
        result = wire.run({"role": "tool"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 境界: 大文字は正規化せず不正として扱う
    def test_run_uppercase_role_is_not_normalized(self):
        result = wire.run({"role": "User"})
        self.assertFalse(result["ok"])

    # 境界: 前後に空白があれば不正として扱う（黙って除去しない）
    def test_run_role_with_spaces_is_not_normalized(self):
        result = wire.run({"role": " user "})
        self.assertFalse(result["ok"])

    # 境界: 空文字は不正として problems に入れる（例外にしない）
    def test_run_empty_string_is_problem(self):
        result = wire.run({"role": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 必須キー（role）が無い時は ValueError にする
    def test_run_missing_role_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "user"})

    # 省略: params を省略すると空の dict とみなされ、role が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（role が str でない）は ValueError にする
    def test_run_non_str_role_raises_value_error(self):
        for bad in (1, 1.5, ["user"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"role": bad})

    # 型が違う時（role が None）も ValueError にする（neo 側の TypeError に届く前に止める）
    def test_run_none_role_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"role": None})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["user"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda role: True):
            out = wire.run({"role": "user"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"role": "tool"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_message_role_check_op")


if __name__ == "__main__":
    unittest.main()
