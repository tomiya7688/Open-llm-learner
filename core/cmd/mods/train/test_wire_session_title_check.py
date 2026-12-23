# wire_session_title_check の試験（unittest）。正常系（範囲内）、境界（1 文字・80 文字・0 文字・81 文字）、範囲外、必須キー欠落、型違い（str 以外・bool）、params の型違い（list・None）、省略時の挙動、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_session_title_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の題名で ok が True になることを確かめる","長さ 1 文字と 80 文字の境界が正常になることを確かめる","長さ 0 文字と 81 文字が範囲外として問題一件になることを確かめる","必須キー（title）が無い時に ValueError になることを確かめる","型が違う時（str 以外・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると空の dict とみなされ、title が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_session_title_check as wire


class TestWireSessionTitleCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の題名なら ok が True で problems が空の dict を返す
    def test_run_returns_ok_for_normal_title(self):
        result = wire.run({"title": "週次の振り返り"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 長さ 1 文字の題名は正常になる
    def test_run_accepts_one_character(self):
        result = wire.run({"title": "A"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 長さ 80 文字の題名は正常になる
    def test_run_accepts_eighty_characters(self):
        result = wire.run({"title": "あ" * 80})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 長さ 0 文字（空文字）は問題一件の ok False になる
    def test_run_rejects_empty_title(self):
        result = wire.run({"title": ""})
        self.assertEqual(result, {"ok": False, "problems": ["題名の長さが範囲外"]})

    # 範囲外: 長さ 81 文字は問題一件の ok False になる
    def test_run_rejects_eighty_one_characters(self):
        result = wire.run({"title": "い" * 81})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["題名の長さが範囲外"])

    # 必須キー（title）が無い時は ValueError にする
    def test_run_missing_title_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "x"})

    # 省略: params を省略すると空の dict とみなされ、title が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（str 以外）は ValueError にする
    def test_run_non_str_title_raises_value_error(self):
        for bad in (1, 1.5, None, ["a"], ("a",)):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"title": bad})

    # 型が違う時（bool）は str ではないので ValueError にする
    def test_run_bool_title_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"title": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["題名"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda title: True):
            out = wire.run({"title": "題名"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"title": "題名"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_session_title_check_op")


if __name__ == "__main__":
    unittest.main()
