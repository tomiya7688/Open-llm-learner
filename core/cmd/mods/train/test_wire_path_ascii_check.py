# wire_path_ascii_check の試験（unittest）。正常系（許可文字だけの名前）、不正系（空・許可外の文字・非ASCII・長すぎ）、境界（260字と261字）、必須キー欠落、型違い（name が str でない）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_path_ascii_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["許可文字だけの名前が ok になることを確かめる","空・許可外の文字・非ASCII の名前が ok にならず problems に1件入ることを確かめる","長さの上限（260字）の境界を確かめる","必須キー（name）が無い時と、params を省略した時に ValueError になることを確かめる","name が str でない時（int・bool・None・list）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_path_ascii_check as wire


class TestWirePathAsciiCheck(unittest.TestCase):
    # {"責務":"run の正常系・不正系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 英数字・ハイフン・アンダースコア・ドット・スラッシュだけなら ok が True になる
    def test_run_accepts_allowed_characters(self):
        result = wire.run({"name": "abc-XYZ_09./x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 不正系: 許可外の文字（空白）が一つでもあれば ok が False で、問題が一件入る
    def test_run_rejects_space(self):
        result = wire.run({"name": "a b"})
        self.assertEqual(result, {"ok": False, "problems": ["保存先の名前が不正"]})

    # 不正系: 非ASCII の文字（日本語）は許可外として ok が False になる
    def test_run_rejects_non_ascii(self):
        result = wire.run({"name": "保存"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["保存先の名前が不正"])

    # 境界: 空の文字列は長さの下限で不正になる
    def test_run_rejects_empty_name(self):
        result = wire.run({"name": ""})
        self.assertEqual(result, {"ok": False, "problems": ["保存先の名前が不正"]})

    # 境界: 長さ260字はちょうど上限なので ok が True になる
    def test_run_accepts_max_length(self):
        result = wire.run({"name": "a" * 260})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 長さ261字は上限を超えるので ok が False になる
    def test_run_rejects_over_max_length(self):
        result = wire.run({"name": "a" * 261})
        self.assertEqual(result, {"ok": False, "problems": ["保存先の名前が不正"]})

    # 範囲外: 許可外の文字が含まれる時の problems は一件だけ（件数は増えない）
    def test_run_problems_has_single_entry(self):
        result = wire.run({"name": "a*b#c"})
        self.assertEqual(len(result["problems"]), 1)

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "abc"})

    # 型が違う時（name が str でない）は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (1, 1.5, None, ["a"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["abc"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 余分なキーは読まれず、必要な name だけで判定される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"name": "abc", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: True):
            out = wire.run({"name": "abc"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "a b"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_path_ascii_check_op")


if __name__ == "__main__":
    unittest.main()
