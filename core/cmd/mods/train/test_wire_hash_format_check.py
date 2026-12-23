# wire_hash_format_check の試験（unittest）。正常系（正しい 64 桁の小文字 16 進数）、範囲外（長さ違い・大文字・非 16 進数字）、境界（63 桁・65 桁）、必須キー欠落、型違い（digest が str でない・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_hash_format_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正しい 64 桁の小文字の 16 進数で ok が True になることを確かめる","長さが 63 桁・65 桁の時に ok が False で問題が一件になることを確かめる","大文字や 16 進数以外の文字を含む時に ok が False になることを確かめる","空文字の時に ok が False になることを確かめる","必須キー（digest）が無い時に ValueError になることを確かめる","型が違う時（digest が str でない）に ValueError になることを確かめる","bool を digest に渡した時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_hash_format_check as wire

# 正しい 64 桁の小文字の 16 進数（試験の基準値）
_VALID = "0123456789abcdef" * 4


class TestWireHashFormatCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 正しい 64 桁の小文字の 16 進数なら ok が True で問題は空
    def test_run_accepts_valid_digest(self):
        result = wire.run({"digest": _VALID})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 63 桁は長さ違いとして ok が False になる
    def test_run_rejects_63_chars(self):
        result = wire.run({"digest": _VALID[:63]})
        self.assertEqual(result, {"ok": False, "problems": ["ハッシュの形式が違う"]})

    # 境界: 65 桁は長さ違いとして ok が False になる
    def test_run_rejects_65_chars(self):
        result = wire.run({"digest": _VALID + "0"})
        self.assertEqual(result, {"ok": False, "problems": ["ハッシュの形式が違う"]})

    # 範囲外: 大文字を含む時は小文字の 16 進数ではないので ok が False
    def test_run_rejects_uppercase_hex(self):
        result = wire.run({"digest": _VALID.upper()})
        self.assertFalse(result["ok"])

    # 範囲外: 16 進数以外の文字（g など）を含む時は ok が False
    def test_run_rejects_non_hex_character(self):
        result = wire.run({"digest": "g" + _VALID[1:]})
        self.assertFalse(result["ok"])

    # 境界: 空文字は長さ違いとして ok が False になる
    def test_run_rejects_empty_string(self):
        result = wire.run({"digest": ""})
        self.assertEqual(result, {"ok": False, "problems": ["ハッシュの形式が違う"]})

    # 省略: params を省略すると空の dict とみなされ、digest が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（digest）が無い時は ValueError にする
    def test_run_missing_digest_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": _VALID})

    # 型が違う時（digest が str でない）は ValueError にする
    def test_run_non_str_digest_raises_value_error(self):
        for bad in (1, 1.5, None, ["a"], b"ab"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"digest": bad})

    # 型が違う時（bool）は str でないので ValueError にする
    def test_run_bool_digest_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"digest": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([_VALID])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda digest: True):
            out = wire.run({"digest": _VALID})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"digest": _VALID[:10]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_hash_format_check_op")


if __name__ == "__main__":
    unittest.main()
