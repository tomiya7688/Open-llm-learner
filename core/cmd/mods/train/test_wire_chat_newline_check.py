# wire_chat_newline_check の試験（unittest）。正常系・範囲外（上限ちょうど、超過、改行を含む超過）、必須キー欠落、型違い（None・int・list・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_newline_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["入力が 1000 文字以下の時に ok になることを確かめる","入力が 1000 文字を超えた時に ok が False になり problems に一件入ることを確かめる","上限ちょうど（1000 文字）は ok になることを確かめる","改行を含む入力は改行も 1 文字として数えることを確かめる","空文字は ok になることを確かめる","必須キー（value）が無い時（省略を含む）に ValueError になることを確かめる","型が違う時（None・int・list・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_chat_newline_check as wire


class TestWireChatNewlineCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 入力が上限より短い時は ok になり、problems は空になる
    def test_run_returns_ok_when_under_limit(self):
        result = wire.run({"value": "こんにちは"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 入力が上限を超えた時は ok が False になり、「入力が 1000 文字を超えている」が一件入る
    def test_run_reports_problem_when_over_limit(self):
        result = wire.run({"value": "a" * 1001})
        self.assertEqual(result, {"ok": False, "problems": ["入力が 1000 文字を超えている"]})

    # 境界: 上限ちょうど（1000 文字）は許容され ok になる
    def test_run_accepts_exact_limit(self):
        result = wire.run({"value": "a" * 1000})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 空文字は ok になる
    def test_run_accepts_empty_string(self):
        result = wire.run({"value": ""})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 改行: 改行を含む入力も改行を 1 文字として数え、超えたら ok が False になる
    def test_run_counts_newlines_as_characters(self):
        # 改行を含めて 1000 文字ちょうど → ok
        self.assertEqual(wire.run({"value": "a" * 999 + "\n"}), {"ok": True, "problems": []})
        # 改行を含めて 1001 文字 → ok が False
        result = wire.run({"value": "a" * 1000 + "\n"})
        self.assertEqual(result, {"ok": False, "problems": ["入力が 1000 文字を超えている"]})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（value）が無い時は ValueError にする
    def test_run_missing_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"text": "abc"})

    # 型が違う時（str でない値。None を含む）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (None, 10, 1.5, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"value": bad})

    # bool は int の部分型だが、str の引数としても型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"value": True})
        with self.assertRaises(ValueError):
            wire.run({"value": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["abc"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda value: True):
            result = wire.run({"value": "abc"})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"value": "a" * 1001}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_newline_check_op")


if __name__ == "__main__":
    unittest.main()
