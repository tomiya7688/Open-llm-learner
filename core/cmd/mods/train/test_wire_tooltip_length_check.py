# wire_tooltip_length_check の試験（unittest）。正常系（範囲内・境界 1 文字と 120 文字）、範囲外（0 文字・121 文字）、必須キー欠落、型違い（非 str・bool）、params の型違い（list・None）、省略時の扱い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_tooltip_length_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の文が ok True と空の problems になることを確かめる","境界（1 文字と 120 文字）が範囲内になることを確かめる","範囲外（0 文字と 121 文字）が ok False と問題文一件になることを確かめる","必須キー（text）が無い時に ValueError になることを確かめる","型が違う時（非 str・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","省略時（params なし）は空の dict とみなされ text 欠落で ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_tooltip_length_check as wire


class TestWireTooltipLengthCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の文は ok が True で problems が空になる
    def test_run_ok_for_normal_text(self):
        result = wire.run({"text": "保存ボタンです"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 1 文字は範囲内として ok になる
    def test_run_accepts_one_character(self):
        result = wire.run({"text": "あ"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 120 文字は範囲内として ok になる
    def test_run_accepts_120_characters(self):
        result = wire.run({"text": "a" * 120})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 0 文字（空文字）は ok が False で問題文が一件になる
    def test_run_rejects_empty_text(self):
        result = wire.run({"text": ""})
        self.assertEqual(result, {"ok": False, "problems": ["ツールチップの長さが範囲外"]})

    # 範囲外: 121 文字は ok が False で問題文が一件になる
    def test_run_rejects_121_characters(self):
        result = wire.run({"text": "a" * 121})
        self.assertEqual(result, {"ok": False, "problems": ["ツールチップの長さが範囲外"]})

    # 範囲外: 文字数はコードポイント数で数えるため、日本語の 120 文字は範囲内、121 文字は範囲外になる
    def test_run_counts_code_points(self):
        self.assertTrue(wire.run({"text": "漢" * 120})["ok"])
        self.assertFalse(wire.run({"text": "漢" * 121})["ok"])

    # 必須キー（text）が無い時は ValueError にする
    def test_run_missing_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "x"})

    # 省略: params を省略すると空の dict とみなされ、text が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（str 以外）は ValueError にする
    def test_run_non_str_text_raises_value_error(self):
        for bad in (1, 1.5, None, ["a"], {"k": "v"}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": bad})

    # 型が違う時（bool）は str ではないので ValueError にする
    def test_run_bool_text_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["text"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda text: True):
            out = wire.run({"text": "x"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"text": "保存ボタンです"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_tooltip_length_check_op")


if __name__ == "__main__":
    unittest.main()
