# wire_chat_search_query_check の試験（unittest）。正常系、範囲外（空・空白のみ・200 文字ちょうど・201 文字・両方の問題）、必須キー欠落、型違い（int・None・list・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_search_query_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["検索語が使えるときに ok になることを確かめる","空の検索語は ok が False になり「検索語が空です」が一件入ることを確かめる","空白だけの検索語も空として扱われることを確かめる","200 文字ちょうどは ok になり、201 文字は長すぎると判定されることを確かめる","空白だけで 201 文字の時は両方の問題が入ることを確かめる","必須キー（query）が無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_chat_search_query_check as wire


class TestWireChatSearchQueryCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 通常の検索語は ok になり、problems は空になる
    def test_run_returns_ok_for_normal_query(self):
        result = wire.run({"query": "猫の写真"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 空の検索語は ok が False になり、「検索語が空です」が一件入る
    def test_run_reports_empty_query(self):
        result = wire.run({"query": ""})
        self.assertEqual(result, {"ok": False, "problems": ["検索語が空です"]})

    # 範囲外: 空白だけの検索語も空として扱われる
    def test_run_reports_whitespace_only_query(self):
        result = wire.run({"query": "   \t "})
        self.assertEqual(result, {"ok": False, "problems": ["検索語が空です"]})

    # 境界: 200 文字ちょうどは許容され ok になる
    def test_run_accepts_exact_length_limit(self):
        result = wire.run({"query": "a" * 200})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 201 文字は長すぎるとして ok が False になり、長さの問題が一件入る
    def test_run_reports_query_over_length_limit(self):
        result = wire.run({"query": "a" * 201})
        self.assertEqual(
            result,
            {"ok": False, "problems": ["検索語は 200 文字以下にしてください"]},
        )

    # 範囲外: 空白だけで 201 文字の時は、空と長すぎるの両方の問題が入る
    def test_run_reports_both_problems(self):
        result = wire.run({"query": " " * 201})
        self.assertEqual(
            result,
            {
                "ok": False,
                "problems": [
                    "検索語が空です",
                    "検索語は 200 文字以下にしてください",
                ],
            },
        )

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（query）が無い時は ValueError にする
    def test_run_missing_query_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"text": "猫"})

    # 型が違う時（str でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (1, 1.5, None, ["猫"], b"cat"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"query": bad})

    # bool は int の部分型だが、str ではないので型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"query": True})
        with self.assertRaises(ValueError):
            wire.run({"query": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["猫"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda query: True):
            result = wire.run({"query": "猫"})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"query": " " * 201}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_search_query_check_op")


if __name__ == "__main__":
    unittest.main()
