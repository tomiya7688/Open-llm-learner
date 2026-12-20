# wire_chat_session_name_check の試験（unittest）。正常系・範囲外（空・空白のみ・80字ちょうど・81字）、必須キー欠落、型違い（int・None・list）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_session_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["名前が空でなく上限以内の時に ok になることを確かめる","名前が空や空白だけの時に ok が False になり problems に一件入ることを確かめる","80字ちょうどは ok になり、81字は ok が False になることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（int・None・list）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_chat_session_name_check as wire


class TestWireChatSessionNameCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 空でなく上限以内の名前は ok になり、problems は空になる
    def test_run_returns_ok_for_normal_name(self):
        result = wire.run({"name": "会話の名前"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 空文字の名前は ok が False になり、「名前が不正」が一件入る
    def test_run_reports_problem_for_empty_name(self):
        result = wire.run({"name": ""})
        self.assertEqual(result, {"ok": False, "problems": ["名前が不正"]})

    # 範囲外: 空白だけの名前は実質的に空とみなし、「名前が不正」が一件入る
    def test_run_reports_problem_for_whitespace_only_name(self):
        result = wire.run({"name": "   "})
        self.assertEqual(result, {"ok": False, "problems": ["名前が不正"]})

    # 境界: 80字ちょうどは許容され ok になる
    def test_run_accepts_exact_max_length(self):
        result = wire.run({"name": "a" * 80})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 81字は上限を超えるので ok が False になり、「名前が不正」が一件入る
    def test_run_reports_problem_over_max_length(self):
        result = wire.run({"name": "a" * 81})
        self.assertEqual(result, {"ok": False, "problems": ["名前が不正"]})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"title": "会話"})

    # 型が違う時（str でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (10, None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["会話"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: True):
            result = wire.run({"name": "会話"})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": ""}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_session_name_check_op")


if __name__ == "__main__":
    unittest.main()
