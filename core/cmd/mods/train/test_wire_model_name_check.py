# wire_model_name_check の試験（unittest）。正常系（問題なし）、境界（20 文字・空文字）、範囲外（長さ超過・許可外の文字・複数の問題）、省略と型違いの params、必須キー欠落、name の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_model_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["英数字・- _ だけの短い名前が ok になることを確かめる","空文字が「空です」の一件の問題になることを確かめる","20 文字ちょうどは ok、21 文字は長さの問題になることを確かめる","許可外の文字（空白・記号・非 ASCII）が問題になることを確かめる","長さと文字の両方が問題の時に二件になることを確かめる","params を省略した時と必須キーが無い時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","name が str でない時（bool を含む）に ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_model_name_check as wire


class TestWireModelNameCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 英数字・ハイフン・アンダースコアだけの短い名前は ok になる
    def test_run_accepts_valid_name(self):
        result = wire.run({"name": "gpt-4_mini"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 空文字は「空です」の一件の問題だけを返す
    def test_run_empty_name_reports_only_empty_problem(self):
        result = wire.run({"name": ""})
        self.assertEqual(result, {"ok": False, "problems": ["空です"]})

    # 境界: 20 文字ちょうどは長さの問題にならない
    def test_run_exactly_20_chars_is_ok(self):
        result = wire.run({"name": "a" * 20})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 21 文字は長さの問題の一件になる
    def test_run_21_chars_reports_length_problem(self):
        result = wire.run({"name": "a" * 21})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["20 文字を超えています"])

    # 範囲外: 空白を含む名前は許可外の文字の問題になる
    def test_run_space_reports_invalid_char_problem(self):
        result = wire.run({"name": "my model"})
        self.assertEqual(
            result,
            {"ok": False, "problems": ["英数字、-、_ 以外の文字が含まれています"]},
        )

    # 範囲外: 記号を含む名前は許可外の文字の問題になる
    def test_run_symbol_reports_invalid_char_problem(self):
        result = wire.run({"name": "model/v1"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 非 ASCII の文字は許可外の文字の問題になる
    def test_run_non_ascii_reports_invalid_char_problem(self):
        result = wire.run({"name": "モデル"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["英数字、-、_ 以外の文字が含まれています"])

    # 範囲外: 長さと文字の両方が問題の時は二件、順序は長さが先になる
    def test_run_reports_both_problems_in_order(self):
        result = wire.run({"name": "a b" * 10})
        self.assertFalse(result["ok"])
        self.assertEqual(
            result["problems"],
            ["20 文字を超えています", "英数字、-、_ 以外の文字が含まれています"],
        )

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "gpt"})

    # 型が違う時（name が str でない）は ValueError にする。bool も str ではないので同じ扱い
    def test_run_non_str_name_raises_value_error(self):
        for bad in (1, 1.5, None, ["gpt"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["gpt"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: True):
            out = wire.run({"name": "gpt"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "a b"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_model_name_check_op")


if __name__ == "__main__":
    unittest.main()
