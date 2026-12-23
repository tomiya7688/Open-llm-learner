# wire_ollama_name_check の試験（unittest）。正常系（合格の名前）、規則外の名前（問題の説明）、境界（64 文字と 65 文字、空文字）、必須キー欠落、型違い（name が str でない・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_ollama_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["合格の名前で ok が True と空の problems になることを確かめる","規則外の名前で ok が False になり、外れた点が problems に入ることを確かめる","64 文字は合格、65 文字は不合格になることを確かめる","空文字と末尾改行を不合格にすることを確かめる","必須キー（name）が無い時に ValueError になることを確かめる","name が str でない時（数値・bool・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_ollama_name_check as wire


class TestWireOllamaNameCheck(unittest.TestCase):
    # {"責務":"run の正常系・規則外・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 規則に合う名前なら ok が True で problems は空になる
    def test_run_accepts_valid_name(self):
        result = wire.run({"name": "llama3.1-8b_q4"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 規則外: 大文字を含む名前は ok が False になり、使える文字の説明が入る
    def test_run_rejects_uppercase_with_character_problem(self):
        result = wire.run({"name": "Llama"})
        self.assertFalse(result["ok"])
        self.assertIn("使える文字は小文字英数字と . _ - です", result["problems"])

    # 規則外: 先頭が記号の名前は先頭の説明が入る
    def test_run_rejects_leading_symbol(self):
        result = wire.run({"name": "-model"})
        self.assertFalse(result["ok"])
        self.assertIn("先頭は小文字英数字にしてください", result["problems"])

    # 境界: 空文字は ok が False で「空です」の説明になる
    def test_run_rejects_empty_name(self):
        result = wire.run({"name": ""})
        self.assertEqual(result, {"ok": False, "problems": ["空です"]})

    # 境界: 64 文字の名前は合格になる
    def test_run_accepts_64_characters(self):
        result = wire.run({"name": "a" * 64})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 65 文字の名前は長さの説明で不合格になる
    def test_run_rejects_65_characters(self):
        result = wire.run({"name": "a" * 65})
        self.assertFalse(result["ok"])
        self.assertIn("64 文字以下にしてください", result["problems"])

    # 境界: 末尾に改行を含む名前は完全一致しないので不合格になる
    def test_run_rejects_trailing_newline(self):
        result = wire.run({"name": "model\n"})
        self.assertFalse(result["ok"])
        self.assertIn("使える文字は小文字英数字と . _ - です", result["problems"])

    # 境界: 問題が複数あれば、外れた点をすべて問題として返す
    def test_run_reports_multiple_problems(self):
        result = wire.run({"name": "-A"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "llama"})

    # 型が違う時（name が str でない）は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (1, 1.5, None, ["llama"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # 型が違う時（name が bool）は str ではないので ValueError にする
    def test_run_bool_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"name": True})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["llama"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（対象の関数を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: True):
            out = wire.run({"name": "llama"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "Llama"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_ollama_name_check_op")


if __name__ == "__main__":
    unittest.main()
