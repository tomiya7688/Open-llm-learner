# wire_color_hex_check の試験（unittest）。正常系（大文字小文字両方）、範囲外（長さ違い・先頭の # 無し・16 進以外・空文字・前後の空白）、必須キー欠落、型違い（int・None・bool など）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_color_hex_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["#RRGGBB の形で ok が True になることを確かめる","大文字小文字の両方が ok になることを確かめる","長さ違い・先頭の # 無し・16 進以外の文字・空文字・前後の空白が problems に入ることを確かめる","必須キー（color）が無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_color_hex_check as wire


class TestWireColorHexCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: #RRGGBB の形（大文字）は ok になり、problems は空になる
    def test_run_returns_ok_for_valid_upper_case(self):
        result = wire.run({"color": "#1A2B3C"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 小文字の 16 進数も ok になる
    def test_run_returns_ok_for_valid_lower_case(self):
        result = wire.run({"color": "#abcdef"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 全部 0 の色も ok になる（境界の値）
    def test_run_accepts_all_zero_color(self):
        result = wire.run({"color": "#000000"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 長さが 7 文字でないと、長さの問題が一件入り ok は False になる
    def test_run_reports_wrong_length(self):
        result = wire.run({"color": "#FFF"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["長さは 7 文字（#RRGGBB）である必要があります"])

    # 範囲外: 先頭の # が無いと、先頭の問題が入る
    def test_run_reports_missing_hash(self):
        result = wire.run({"color": "1A2B3C"})
        self.assertFalse(result["ok"])
        self.assertIn("先頭は # である必要があります", result["problems"])

    # 範囲外: 16 進数以外の文字があると、16 進数の問題が入る
    def test_run_reports_non_hex_character(self):
        result = wire.run({"color": "#GG0000"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["16 進数（0-9, A-F）のみ使えます"])

    # 範囲外: 空文字は長さと先頭の両方の問題が入る
    def test_run_reports_empty_string(self):
        result = wire.run({"color": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)

    # 範囲外: 前後に空白があると ok にならない（空白は許さない）
    def test_run_rejects_surrounding_spaces(self):
        result = wire.run({"color": " #1A2B3C"})
        self.assertFalse(result["ok"])
        self.assertTrue(result["problems"])

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（color）が無い時は ValueError にする
    def test_run_missing_color_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"colour": "#1A2B3C"})

    # 型が違う時（str でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (123, 1.5, None, ["#1A2B3C"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"color": bad})

    # bool は型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"color": True})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["#1A2B3C"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（検査の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda color: True):
            result = wire.run({"color": "#1A2B3C"})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"color": "#GG0000"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_color_hex_check_op")


if __name__ == "__main__":
    unittest.main()
