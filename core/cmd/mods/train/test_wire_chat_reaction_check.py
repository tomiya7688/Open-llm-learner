# wire_chat_reaction_check の試験（unittest）。正常系（good・bad・none）、範囲外（未許可の値・空文字）、必須キー欠落、型違い（int・None・list・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_reaction_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["許可された値（good・bad・none）が ok になることを確かめる","未許可の値は ok が False になり problems に一件入ることを確かめる","空文字は未許可として ok が False になることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool・int・None・list を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_chat_reaction_check as wire


class TestWireChatReactionCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: good は許可された値なので ok になり、problems は空になる
    def test_run_accepts_good(self):
        result = wire.run({"reaction": "good"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: bad は許可された値なので ok になり、problems は空になる
    def test_run_accepts_bad(self):
        result = wire.run({"reaction": "bad"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: none は許可された値なので ok になり、problems は空になる
    def test_run_accepts_none_string(self):
        result = wire.run({"reaction": "none"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 未許可の値は ok が False になり、理由が一件入る
    def test_run_reports_problem_when_not_allowed(self):
        result = wire.run({"reaction": "like"})
        self.assertEqual(
            result,
            {
                "ok": False,
                "problems": ["reaction は good・bad・none のいずれかである必要があります"],
            },
        )

    # 範囲外: 大文字の GOOD は許可されていないので ok が False になる
    def test_run_is_case_sensitive(self):
        result = wire.run({"reaction": "GOOD"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 空文字は未許可の値として ok が False になり、型違いにはならない
    def test_run_empty_string_is_not_allowed(self):
        result = wire.run({"reaction": ""})
        self.assertEqual(result["ok"], False)
        self.assertEqual(len(result["problems"]), 1)

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（reaction）が無い時は ValueError にする
    def test_run_missing_reaction_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"emoji": "good"})

    # 型が違う時（str でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (1, 1.5, None, ["good"], {"a": 1}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"reaction": bad})

    # bool は型違いとして ValueError にする（str の検査で弾く）
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"reaction": True})
        with self.assertRaises(ValueError):
            wire.run({"reaction": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["good"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda reaction: True):
            result = wire.run({"reaction": "good"})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"reaction": "like"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_reaction_check_op")


if __name__ == "__main__":
    unittest.main()
