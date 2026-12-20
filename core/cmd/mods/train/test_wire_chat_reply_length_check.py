# wire_chat_reply_length_check の試験（unittest）。正常系（許可された値）、範囲外（不正な文字列・空文字・大文字）、必須キー欠落、型違い（int・float・bool・None・list）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_reply_length_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["short・normal・long の時に ok になることを確かめる","許可されていない文字列の時に ok が False になり problems に一件入ることを確かめる","空文字と大文字の値は範囲外として ok が False になることを確かめる","必須キー（value）が無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_chat_reply_length_check as wire


class TestWireChatReplyLengthCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: short は許可された値なので ok になり、problems は空になる
    def test_run_accepts_short(self):
        result = wire.run({"value": "short"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: normal は許可された値なので ok になる
    def test_run_accepts_normal(self):
        result = wire.run({"value": "normal"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: long は許可された値なので ok になる
    def test_run_accepts_long(self):
        result = wire.run({"value": "long"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 許可されていない文字列の時は ok が False になり、問題が一件入る
    def test_run_reports_problem_for_unknown_value(self):
        result = wire.run({"value": "huge"})
        self.assertEqual(result["ok"], False)
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("huge", result["problems"][0])

    # 範囲外: 空文字は許可されていないので ok が False になる
    def test_run_rejects_empty_string(self):
        result = wire.run({"value": ""})
        self.assertEqual(result["ok"], False)
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 大文字の値は完全一致のみ許可するので ok が False になる
    def test_run_rejects_uppercase_value(self):
        result = wire.run({"value": "SHORT"})
        self.assertEqual(result["ok"], False)

    # 必須キー（value）が無い時は ValueError にする（省略を含む）
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キーの名前が違う時も、value が無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"length": "short"})

    # 型が違う時（str でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (1, 1.5, None, ["short"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"value": bad})

    # bool は str ではないので、型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"value": True})
        with self.assertRaises(ValueError):
            wire.run({"value": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["short"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda value: True):
            result = wire.run({"value": "short"})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"value": "huge"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_reply_length_check_op")


if __name__ == "__main__":
    unittest.main()
