# wire_layer_count_check の試験（unittest）。正常系（問題なし・問題あり）、長さの境界（0・1・64・65）、使用文字と最後の文字の検査、必須キー欠落、型違い（layers が str でない・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_layer_count_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正しい並び（MWGA）で ok が True になり problems が空であることを確かめる","使えない文字や最後の文字の違反で ok が False になり問題が並ぶことを確かめる","空文字では長さの問題だけが出て最後の文字の検査が飛ばされることを確かめる","長さ 64 は通り、65 は範囲外として報告されることを確かめる","layers が str でない時（int・bool・None）に ValueError になることを確かめる","必須キー（layers）が無い時と、省略された時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_layer_count_check as wire


class TestWireLayerCountCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 仕様に合う並び（MWGA）は ok が True で problems が空になる
    def test_run_valid_layers_is_ok(self):
        result = wire.run({"layers": "MWGA"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 最後の文字が G の一文字（長さ 1）は ok になる
    def test_run_single_char_g_is_ok(self):
        result = wire.run({"layers": "G"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 使えない文字（X）と最後の文字（W）の違反が両方問題として並ぶ
    def test_run_reports_bad_char_and_last_char(self):
        result = wire.run({"layers": "MWGX"})
        self.assertFalse(result["ok"])
        self.assertEqual(
            result["problems"],
            ["使えない文字があります: X", "最後の文字は G か A にしてください"],
        )

    # 範囲外: 小文字は使えない文字として報告される
    def test_run_lowercase_is_bad_char(self):
        result = wire.run({"layers": "mwga"})
        self.assertFalse(result["ok"])
        self.assertEqual(
            result["problems"],
            ["使えない文字があります: agmw", "最後の文字は G か A にしてください"],
        )

    # 境界: 空文字では長さの問題だけが出て、最後の文字の検査は飛ばされる
    def test_run_empty_reports_length_only(self):
        result = wire.run({"layers": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["長さが 1〜64 の範囲外です: 0"])

    # 境界: 長さ 64 は範囲内（最後が A なら ok）
    def test_run_length_64_is_ok(self):
        result = wire.run({"layers": "M" * 63 + "A"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 長さ 65 は範囲外として報告される
    def test_run_length_65_is_reported(self):
        result = wire.run({"layers": "M" * 64 + "A"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["長さが 1〜64 の範囲外です: 65"])

    # 範囲外: 最後の文字だけが違う時は最後の文字の問題一件になる
    def test_run_only_last_char_problem(self):
        result = wire.run({"layers": "MWGM"})
        self.assertEqual(result, {"ok": False, "problems": ["最後の文字は G か A にしてください"]})

    # 必須キー（layers）が無い時は ValueError にする
    def test_run_missing_layers_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "MWGA"})

    # 省略: params を省略すると空の dict とみなされ、layers が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（layers が str でない）は ValueError にする。bool は str ではないので同じく拒否する
    def test_run_non_str_layers_raises_value_error(self):
        for bad in (1, 1.5, None, ["M"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"layers": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["MWGA"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda layers: True):
            out = wire.run({"layers": "MWGA"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"layers": "MWGX"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_layer_count_check_op")


if __name__ == "__main__":
    unittest.main()
