# wire_eval_set_name_check の試験（unittest）。正常系（命名規則に合う・合わない）、境界（1文字・40文字・41文字）、末尾改行、必須キー欠落、型違い（name が str でない・bool）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_eval_set_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["命名規則に合う名前で ok が True になることを確かめる","命名規則に合わない名前で ok が False と問題の一覧になることを確かめる","境界（1文字・40文字・41文字）を確かめる","末尾改行を含む名前は合わないことを確かめる","必須キー（name）が無い時に ValueError になることを確かめる","型が違う時（name が str でない、bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_eval_set_name_check as wire

# 命名規則に合わない時の問題の文言（neo 側と同じ文言）
_PROBLEM = "評価セット名は英小文字・数字・_・- の 1〜40 文字で指定してください"


class TestWireEvalSetNameCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 命名規則に合う名前なら ok が True で problems は空
    def test_run_returns_ok_for_valid_name(self):
        result = wire.run({"name": "eval_set-01"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 命名規則に合わない名前（大文字を含む）は ok が False で問題を一件返す
    def test_run_returns_problem_for_uppercase_name(self):
        result = wire.run({"name": "Eval"})
        self.assertEqual(result, {"ok": False, "problems": [_PROBLEM]})

    # 範囲外: 空文字は 1 文字以上の規則に合わないので問題になる
    def test_run_empty_name_is_problem(self):
        result = wire.run({"name": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], [_PROBLEM])

    # 境界: 1 文字の名前は合格する
    def test_run_one_character_name_is_ok(self):
        self.assertTrue(wire.run({"name": "a"})["ok"])

    # 境界: 40 文字の名前は合格し、41 文字は問題になる
    def test_run_length_boundary_40_ok_41_problem(self):
        self.assertTrue(wire.run({"name": "a" * 40})["ok"])
        result = wire.run({"name": "a" * 41})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], [_PROBLEM])

    # 範囲外: 末尾に改行があると fullmatch で一致しないため問題になる
    def test_run_trailing_newline_is_problem(self):
        result = wire.run({"name": "eval\n"})
        self.assertFalse(result["ok"])

    # 範囲外: 空白や記号（. など）を含む名前は問題になる
    def test_run_symbols_and_spaces_are_problems(self):
        for bad in ("a b", "a.b", "評価"):
            with self.subTest(bad=bad):
                self.assertFalse(wire.run({"name": bad})["ok"])

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "eval"})

    # 型が違う時（name が str でない）は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (1, 1.5, None, ["eval"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # 型が違う時（name が bool）は str でないので ValueError にする
    def test_run_bool_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"name": True})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["eval"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: True):
            out = wire.run({"name": "eval"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "Eval"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_eval_set_name_check_op")


if __name__ == "__main__":
    unittest.main()
