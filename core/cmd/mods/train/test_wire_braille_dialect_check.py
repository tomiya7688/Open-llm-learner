#!/usr/bin/env python3
# 点字（wire_braille_check）・方言（wire_dialect_check）・手話の語順（wire_sign_gloss_check）の wire の試験（unittest）。
# 正常系（点字の文字列、方言の置換と changes、ガロス文字列）、必須キー欠落・型違い（ValueError）、params の型違い（TypeError）、
# 方言の向きと地域の不正、中身の不正（モジュールの ValueError）の伝播、params が変更されないこと、OP_NAME と assist_ops_text_aids の登録を確かめる。
# {"責務":{"WireBrailleDialectTest":"三つの wire の run と OP_NAME が設計どおりで、不正な入力を TypeError・ValueError にすることを確かめる"},
#  "処理":["点字の正常系と検査を確かめる","方言の正常系・向き・地域の検査を確かめる","手話の語順の正常系と検査を確かめる","params の型違いと変更されないことを確かめる","OP_NAME と登録の鍵を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wire_braille_check as braille_wire  # noqa: E402
import wire_dialect_check as dialect_wire  # noqa: E402
import wire_sign_gloss_check as gloss_wire  # noqa: E402


# {"責務":"点字の wire の振る舞いを確かめる","処理":["正常系の点字の文字列を確かめる","欠落・型違い・params の型違いを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{}}
class TestWireBrailleCheck(unittest.TestCase):
    # {"責務":"点字の正常系で、モジュールの変換結果を包んだ dict が返ることを確かめる","処理":["仮名と数字を渡す","braille のキーを持つ dict で、変換結果と一致することを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{}}
    def test_run_returns_braille_dict(self):
        result = braille_wire.run({"text": "あ1"})
        self.assertEqual(set(result), {"braille"})
        # 「あ」は点 1、数符（点 3・4・5・6）と数字の「1」（点 1）の順になる
        self.assertEqual(result["braille"], "\u2801" + "\u283c" + "\u2801")

    # {"責務":"点字の空文字の正常系を確かめる","処理":["空の文字列を渡す","空の文字列が返ることを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{}}
    def test_run_accepts_empty_text(self):
        self.assertEqual(braille_wire.run({"text": ""}), {"braille": ""})

    # {"責務":"点字の必須キー欠落と型違いを ValueError にすることを確かめる","処理":["text の欠落を渡す","text の型違い（数値・None）を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{}}
    def test_missing_or_wrong_type_raises_value_error(self):
        with self.assertRaises(ValueError):
            braille_wire.run({})
        with self.assertRaises(ValueError):
            braille_wire.run({"text": 1})
        with self.assertRaises(ValueError):
            braille_wire.run({"text": None})

    # {"責務":"点字の params の型違いを TypeError にすることを確かめる","処理":["文字列・リスト・None を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{}}
    def test_non_dict_params_raises_type_error(self):
        for bad in ("あ", ["あ"], None):
            with self.assertRaises(TypeError):
                braille_wire.run(bad)

    # {"責務":"点字で対応しない文字の ValueError がモジュールから伝わることを確かめる","処理":["英字を渡す","ValueError になることを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{}}
    def test_unsupported_char_propagates(self):
        with self.assertRaises(ValueError):
            braille_wire.run({"text": "a"})

    # {"責務":"点字の params が変更されないことを確かめる","処理":["入力を複製して渡す","実行後に入力が同じことを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{}}
    def test_params_not_mutated(self):
        params = {"text": "かな"}
        original = copy.deepcopy(params)
        braille_wire.run(params)
        self.assertEqual(params, original)


# {"責務":"方言の wire の振る舞いを確かめる","処理":["正常系の置換と changes を確かめる","向き・地域・キーの検査を確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{}}
class TestWireDialectCheck(unittest.TestCase):
    # {"責務":"方言の正常系（標準語から方言へ）の置換と changes を確かめる","処理":["関西の語を含む文を渡す","text と changes の位置を確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{}}
    def test_to_dialect_replaces_and_reports_changes(self):
        result = dialect_wire.run({"text": "ありがとう", "region": "kansai", "direction": "to_dialect"})
        self.assertEqual(result["text"], "おおきに")
        self.assertEqual(result["changes"], [{"from": "ありがとう", "to": "おおきに", "position": 0}])

    # {"責務":"方言の正常系（方言から標準語へ）の置換を確かめる","処理":["東北の語を渡す","標準語に戻ることを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{}}
    def test_to_standard_reverts_dialect(self):
        result = dialect_wire.run({"text": "めんこい", "region": "tohoku", "direction": "to_standard"})
        self.assertEqual(result["text"], "可愛い")

    # {"責務":"方言の対応表に無い語は触らないことを確かめる","処理":["対応表に無い文を渡す","文が変わらず changes が空であることを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{}}
    def test_unknown_words_are_kept(self):
        result = dialect_wire.run({"text": "空", "region": "kansai", "direction": "to_dialect"})
        self.assertEqual(result, {"text": "空", "changes": []})

    # {"責務":"方言の direction が不正な時に ValueError にすることを確かめる","処理":["対応しない向きを渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{}}
    def test_invalid_direction_raises_value_error(self):
        with self.assertRaises(ValueError):
            dialect_wire.run({"text": "a", "region": "kansai", "direction": "both"})

    # {"責務":"方言の region が不正な時にモジュールの ValueError が伝わることを確かめる","処理":["対応しない地域と None を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{}}
    def test_invalid_region_propagates(self):
        with self.assertRaises(ValueError):
            dialect_wire.run({"text": "a", "region": "osaka", "direction": "to_dialect"})
        with self.assertRaises(ValueError):
            dialect_wire.run({"text": "a", "region": None, "direction": "to_dialect"})

    # {"責務":"方言の必須キー欠落と型違いを ValueError にすることを確かめる","処理":["キーを一つずつ欠いた入力を渡す","text の型違いを渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{}}
    def test_missing_or_wrong_type_raises_value_error(self):
        full = {"text": "ありがとう", "region": "kansai", "direction": "to_dialect"}
        for key in full:
            partial = {k: v for k, v in full.items() if k != key}
            with self.assertRaises(ValueError):
                dialect_wire.run(partial)
        with self.assertRaises(ValueError):
            dialect_wire.run({**full, "text": True})

    # {"責務":"方言の params の型違いを TypeError にすることを確かめる","処理":["文字列・リストを渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{}}
    def test_non_dict_params_raises_type_error(self):
        for bad in ("ありがとう", ["ありがとう"]):
            with self.assertRaises(TypeError):
                dialect_wire.run(bad)

    # {"責務":"方言の params が変更されないことを確かめる","処理":["入力を複製して渡す","実行後に入力が同じことを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{}}
    def test_params_not_mutated(self):
        params = {"text": "ありがとう", "region": "kansai", "direction": "to_dialect"}
        original = copy.deepcopy(params)
        dialect_wire.run(params)
        self.assertEqual(params, original)


# {"責務":"手話の語順の wire の振る舞いを確かめる","処理":["正常系のガロス文字列を確かめる","欠落・型違い・params の型違いを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{}}
class TestWireSignGlossCheck(unittest.TestCase):
    # {"責務":"手話の正常系で、モジュールの結果（gloss と unknown）が返ることを確かめる","処理":["対応表の語の短文を渡す","gloss と unknown の両方が無いことを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{}}
    def test_run_returns_gloss_and_unknown(self):
        result = gloss_wire.run({"text": "こんにちは"})
        self.assertEqual(set(result), {"gloss", "unknown"})
        self.assertEqual(result["unknown"], [])

    # {"責務":"手話の未対応語が unknown に入ることを確かめる","処理":["対応表に無い語を含む文を渡す","unknown に語が入ることを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{}}
    def test_unknown_words_are_reported(self):
        result = gloss_wire.run({"text": "宇宙"})
        self.assertTrue(result["unknown"])

    # {"責務":"手話の必須キー欠落と型違いを ValueError にすることを確かめる","処理":["text の欠落を渡す","text の型違いを渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{}}
    def test_missing_or_wrong_type_raises_value_error(self):
        with self.assertRaises(ValueError):
            gloss_wire.run({})
        with self.assertRaises(ValueError):
            gloss_wire.run({"text": ["こんにちは"]})

    # {"責務":"手話の params の型違いを TypeError にすることを確かめる","処理":["文字列とリストを渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{}}
    def test_non_dict_params_raises_type_error(self):
        for bad in ("こんにちは", ["こんにちは"]):
            with self.assertRaises(TypeError):
                gloss_wire.run(bad)


# {"責務":"三つの wire の OP_NAME と、文字の補助の登録の鍵を確かめる","処理":["OP_NAME の値を確かめる","assist_ops_text_aids の OPS に三つの鍵があることを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{}}
class TestTextAidOpNames(unittest.TestCase):
    # {"責務":"OP_NAME の値が設計どおりかを確かめる","処理":["三つの wire の OP_NAME を比べる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{}}
    def test_op_names(self):
        self.assertEqual(braille_wire.OP_NAME, "utility_braille_op")
        self.assertEqual(dialect_wire.OP_NAME, "utility_dialect_op")
        self.assertEqual(gloss_wire.OP_NAME, "utility_sign_gloss_op")

    # {"責務":"登録の一覧に三つの鍵があることを確かめる","処理":["assist_ops_text_aids を読み、OPS の鍵を集める"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"読込":"trainer を読み込む"}}
    def test_registry_keys(self):
        import assist_ops_text_aids
        self.assertEqual(
            set(assist_ops_text_aids.OPS),
            {"utility_braille_op", "utility_dialect_op", "utility_sign_gloss_op"},
        )


if __name__ == "__main__":
    unittest.main()
