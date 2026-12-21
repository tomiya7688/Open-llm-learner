# wire_cli_flag_check の試験（unittest）。正常系（形式に合う引数名）、範囲外（形式に合わない引数名・末尾改行）、必須キー欠落、型違い（int・None・bool・list）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_cli_flag_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["形式に合う引数名は {\"result\": True} になることを確かめる","形式に合わない引数名は {\"result\": False} になることを確かめる","末尾改行を含む引数名は形式違いとして False になることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_cli_flag_check as wire


class TestWireCliFlagCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 形式に合う引数名は True として {"result": True} に包まれる
    def test_run_returns_true_for_valid_flag(self):
        self.assertEqual(wire.run({"flag": "--verbose"}), {"result": True})
        self.assertEqual(wire.run({"flag": "--max-len2"}), {"result": True})

    # 範囲外: 形式に合わない引数名は False として {"result": False} に包まれる
    def test_run_returns_false_for_invalid_flag(self):
        for bad in ("verbose", "-v", "--", "--Verbose", "--1abc", "--a_b", "--a b", ""):
            with self.subTest(flag=bad):
                self.assertEqual(wire.run({"flag": bad}), {"result": False})

    # 範囲外: 末尾に改行があると形式違いとして False になる（fullmatch の確認）
    def test_run_trailing_newline_is_invalid(self):
        self.assertEqual(wire.run({"flag": "--verbose\n"}), {"result": False})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（flag）が無い時は ValueError にする
    def test_run_missing_flag_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"name": "--verbose"})

    # 型が違う時（str でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (1, 1.5, None, ["--verbose"], b"--verbose"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"flag": bad})

    # bool は型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"flag": True})
        with self.assertRaises(ValueError):
            wire.run({"flag": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["--verbose"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda flag: "yes"):
            result = wire.run({"flag": "--x"})
        self.assertEqual(result, {"result": "yes"})

    # 戻り値が dict の時は包まずにそのまま返す
    def test_run_returns_dict_result_as_is(self):
        with mock.patch.object(wire, "_TARGET", lambda flag: {"ok": True}):
            result = wire.run({"flag": "--x"})
        self.assertEqual(result, {"ok": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"flag": "not-a-flag"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_cli_flag_check_op")


if __name__ == "__main__":
    unittest.main()
