# wire_nonempty_str_check の試験（unittest）。正常系（問題なし）、範囲外（空・空白のみ・長さの上限の境界）、複数の問題、必須キー欠落、型違い、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_nonempty_str_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["問題が無い文字列で ok が True になることを確かめる","空や空白だけの文字列で問題が出ることを確かめる","200 文字ちょうどは ok、201 文字は問題になることを確かめる","空白だけで 200 文字を超える時は問題が二つ出ることを確かめる","必須キー（text）が無い時に ValueError になることを確かめる","型が違う時（int・None・list・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_nonempty_str_check as wire


class TestWireNonemptyStrCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 問題のない文字列は ok が True で problems が空になる
    def test_run_returns_ok_for_normal_text(self):
        result = wire.run({"text": "こんにちは"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 空の文字列は問題にする
    def test_run_empty_string_is_problem(self):
        result = wire.run({"text": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["空の文字列です"])

    # 範囲外: 空白だけ（半角・タブ・改行・全角空白）の文字列も問題にする
    def test_run_whitespace_only_is_problem(self):
        for bad in (" ", "\t\n", "\u3000\u3000", " \t\u3000\n"):
            with self.subTest(bad=bad):
                result = wire.run({"text": bad})
                self.assertFalse(result["ok"])
                self.assertEqual(result["problems"], ["空の文字列です"])

    # 境界: 前後に空白があっても中身があれば問題にしない
    def test_run_text_with_surrounding_spaces_is_ok(self):
        result = wire.run({"text": "  a  "})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 長さがちょうど 200 文字なら問題にしない
    def test_run_exactly_max_length_is_ok(self):
        result = wire.run({"text": "a" * 200})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 201 文字は長さの問題にし、実際の文字数を説明に含める
    def test_run_one_over_max_length_is_problem(self):
        result = wire.run({"text": "a" * 201})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("201", result["problems"][0])

    # 範囲外: 空白を含めた元の長さで数えるため、末尾の空白で 201 文字になれば問題にする
    def test_run_counts_surrounding_spaces_for_length(self):
        result = wire.run({"text": "a" * 200 + " "})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 空白だけで 200 文字を超える時は、空と長さの二つの問題が順に出る
    def test_run_whitespace_over_max_length_gives_two_problems(self):
        result = wire.run({"text": " " * 201})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)
        self.assertEqual(result["problems"][0], "空の文字列です")

    # 必須キー（text）が無い時は ValueError にする
    def test_run_missing_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "a"})

    # 省略: params を省略すると空の dict とみなされ、text が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（str でない）は ValueError にする。bool も str ではないので同じ扱い
    def test_run_non_str_text_raises_value_error(self):
        for bad in (1, None, ["a"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["a"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 宣言にない余分なキーは無視され、正常に検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"text": "a", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda text: True):
            out = wire.run({"text": "a"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"text": " " * 201}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_nonempty_str_check_op")


if __name__ == "__main__":
    unittest.main()
