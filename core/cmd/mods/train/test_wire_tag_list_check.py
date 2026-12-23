# wire_tag_list_check の試験（unittest）。正常系（合格）、件数と長さの境界（1件・20件・長さ1・32）、範囲外（件数 0 と 21、長さ 0 と 33）、必須キー欠落、型違い（tags が list でない、bool、要素が str でない）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_tag_list_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["合格の時に ok が True で problems が空になることを確かめる","件数の境界（1件と20件は合格、0件と21件は不合格）を確かめる","長さの境界（1文字と32文字は合格、0文字と33文字は不合格）を確かめる","tags が必須で、欠けると ValueError になることを確かめる","tags が list でない時、または要素が str でない時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_tag_list_check as wire


class TestWireTagListCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 件数と長さが範囲内なら ok が True で problems が空になる
    def test_run_accepts_valid_tags(self):
        result = wire.run({"tags": ["python", "ml"]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 件数 1 件（下限）は合格になる
    def test_run_accepts_single_tag(self):
        result = wire.run({"tags": ["a"]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 件数 20 件（上限）は合格になる
    def test_run_accepts_twenty_tags(self):
        result = wire.run({"tags": ["t"] * 20})
        self.assertTrue(result["ok"])

    # 範囲外: 件数 0 件は不合格になり、問題が一件以上入る
    def test_run_rejects_empty_tag_list(self):
        result = wire.run({"tags": []})
        self.assertFalse(result["ok"])
        self.assertTrue(result["problems"])

    # 範囲外: 件数 21 件は不合格になる
    def test_run_rejects_twenty_one_tags(self):
        result = wire.run({"tags": ["t"] * 21})
        self.assertFalse(result["ok"])

    # 境界: 長さ 1 文字（下限）と 32 文字（上限）は合格になる
    def test_run_accepts_length_boundaries(self):
        for tag in ("a", "x" * 32):
            with self.subTest(tag=tag):
                self.assertTrue(wire.run({"tags": [tag]})["ok"])

    # 範囲外: 長さ 0 文字や 33 文字は不合格になる
    def test_run_rejects_length_out_of_range(self):
        for tag in ("", "x" * 33):
            with self.subTest(length=len(tag)):
                self.assertFalse(wire.run({"tags": [tag]})["ok"])

    # 必須キー（tags）が無い時は ValueError にする（省略時も同じ）
    def test_run_missing_tags_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": ["a"]})
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（tags が list でない）は ValueError にする
    def test_run_non_list_tags_raises_value_error(self):
        for bad in ("abc", ("a",), None, 3, True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"tags": bad})

    # 型が違う時（要素が str でない）は ValueError にする（neo の TypeError ではなく操作の規格に合わせる）
    def test_run_non_str_element_raises_value_error(self):
        for bad in (1, None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"tags": ["ok", bad]})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"tags": ["a"]}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda tags: True):
            out = wire.run({"tags": ["a"]})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"tags": ["a", "b"]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_tag_list_check_op")


if __name__ == "__main__":
    unittest.main()
