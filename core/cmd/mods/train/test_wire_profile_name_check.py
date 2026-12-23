# wire_profile_name_check の試験（unittest）。正常系（問題なし）、範囲外（空・空白のみ・長すぎ・制御文字）、境界（30 文字は可・31 文字は不可）、複数の問題の順序、必須キー欠落、型違い（name が str でない・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_profile_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["問題が無い名前で ok が True になることを確かめる","空・空白のみの名前で「空」の問題が入ることを確かめる","31 文字の名前で「長すぎ」になり、30 文字は問題にならないことを確かめる","制御文字を含む名前で「制御文字」の問題が入ることを確かめる","複数の問題が「空」「長すぎ」「制御文字」の順に並ぶことを確かめる","name が無い時（省略を含む）に ValueError になることを確かめる","name が str でない時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_profile_name_check as wire


class TestWireProfileNameCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 問題の無い名前では ok が True で problems は空の一覧になる
    def test_run_valid_name_is_ok(self):
        result = wire.run({"name": "Tomiya"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 空文字の名前は「名前が空です」の問題になる
    def test_run_empty_name_reports_empty(self):
        result = wire.run({"name": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["名前が空です"])

    # 範囲外: 空白だけの名前も空として扱う
    def test_run_whitespace_only_name_reports_empty(self):
        result = wire.run({"name": "   "})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["名前が空です"])

    # 境界: 30 文字ちょうどは問題にしない
    def test_run_thirty_chars_is_ok(self):
        result = wire.run({"name": "a" * 30})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 31 文字は「長すぎ」の問題になる
    def test_run_thirty_one_chars_reports_too_long(self):
        result = wire.run({"name": "a" * 31})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["名前は 30 文字以内にしてください"])

    # 境界: 文字数はコードポイント数で数えるため、日本語 30 文字は可、31 文字は不可
    def test_run_counts_code_points(self):
        self.assertTrue(wire.run({"name": "あ" * 30})["ok"])
        self.assertFalse(wire.run({"name": "あ" * 31})["ok"])

    # 範囲外: 改行を含む名前は「制御文字」の問題になる
    def test_run_newline_reports_control_char(self):
        result = wire.run({"name": "a\nb"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["名前に制御文字を含めることはできません"])

    # 範囲外: タブを含む名前も制御文字の問題になる
    def test_run_tab_reports_control_char(self):
        result = wire.run({"name": "a\tb"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["名前に制御文字を含めることはできません"])

    # 複数の問題: 空白のみで 31 文字かつ制御文字の時、「空」「長すぎ」「制御文字」の順に一件ずつ入る
    def test_run_multiple_problems_keep_order(self):
        result = wire.run({"name": "\t" * 31})
        self.assertFalse(result["ok"])
        self.assertEqual(
            result["problems"],
            [
                "名前が空です",
                "名前は 30 文字以内にしてください",
                "名前に制御文字を含めることはできません",
            ],
        )

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "Tomiya"})

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（name が str でない）は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (1, 1.5, None, ["a"], {"x": 1}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # 型が違う時（bool）は str でないので ValueError にする
    def test_run_bool_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"name": True})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["Tomiya"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: True):
            out = wire.run({"name": "Tomiya"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "a\nb" * 11}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_profile_name_check_op")


if __name__ == "__main__":
    unittest.main()
