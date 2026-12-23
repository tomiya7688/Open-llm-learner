# wire_sha256_format_check の試験（unittest）。正常系（小文字 64 桁は ok）、範囲外（大文字・長さ違い・16 進以外・空白・複数の問題）、必須キー欠落、型違い（str 以外、bool）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_sha256_format_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正しい小文字 64 桁が ok になることを確かめる","大文字・長さ違い・16 進以外の文字・前後の空白が問題として並ぶことを確かめる","複数の問題が順序を保って並ぶことを確かめる","digest の欠落と型違い（str 以外、bool）が ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_sha256_format_check as wire

# 試験に使う正しい SHA-256 表記（小文字 64 桁）
VALID = "a" * 64


class TestWireSha256FormatCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 小文字 64 桁の 16 進数は ok が True で problems が空になる
    def test_run_valid_lowercase_digest_is_ok(self):
        result = wire.run({"digest": VALID})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 0-9 と a-f を混ぜた 64 桁も ok になる
    def test_run_mixed_hex_digits_is_ok(self):
        digest = "0123456789abcdef" * 4
        result = wire.run({"digest": digest})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 大文字が含まれると問題になり、ok は False になる
    def test_run_uppercase_hex_is_reported(self):
        result = wire.run({"digest": "A" + "a" * 63})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("大文字", result["problems"][0])

    # 範囲外: 長さが違うと、実際の長さを含む問題になる
    def test_run_wrong_length_reports_actual_length(self):
        result = wire.run({"digest": "a" * 10})
        self.assertFalse(result["ok"])
        self.assertIn("実際 10 文字", result["problems"][0])

    # 範囲外: 空文字列は長さの問題として扱われる
    def test_run_empty_string_is_length_problem(self):
        result = wire.run({"digest": ""})
        self.assertFalse(result["ok"])
        self.assertIn("実際 0 文字", result["problems"][0])

    # 範囲外: 16 進数以外の文字（記号）が含まれると問題になる
    def test_run_non_hex_character_is_reported(self):
        result = wire.run({"digest": "g" + "a" * 63})
        self.assertFalse(result["ok"])
        self.assertTrue(any("16 進数" in p for p in result["problems"]))

    # 範囲外: 前後の空白は除去されず、長さと文字種の問題として報告される
    def test_run_surrounding_whitespace_is_not_stripped(self):
        result = wire.run({"digest": " " + VALID + " "})
        self.assertFalse(result["ok"])
        self.assertTrue(any("実際 66 文字" in p for p in result["problems"]))
        self.assertTrue(any("16 進数" in p for p in result["problems"]))

    # 範囲外: 大文字・長さ違い・記号が同時にあれば、問題の数だけ順序を保って並ぶ
    def test_run_multiple_problems_keep_order(self):
        result = wire.run({"digest": "AB-"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 3)
        self.assertIn("長さ", result["problems"][0])
        self.assertIn("大文字", result["problems"][1])
        self.assertIn("16 進数", result["problems"][2])

    # 省略: params を省略すると空の dict とみなされ、digest が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（digest）が無い時は ValueError にする
    def test_run_missing_digest_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": VALID})

    # 型が違う時（digest が str でない）は ValueError にする
    def test_run_non_str_digest_raises_value_error(self):
        for bad in (b"a" * 64, 123, None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"digest": bad})

    # 型が違う時（bool）は、整数ではないが str でもないので ValueError にする
    def test_run_bool_digest_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"digest": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([VALID])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda digest: True):
            out = wire.run({"digest": VALID})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"digest": "A" + "a" * 63}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_sha256_format_check_op")


if __name__ == "__main__":
    unittest.main()
