# wire_data_version_check の試験（unittest）。正常系（形が正しい版・先頭 v の無い版）、境界（v1・v0・先頭 0・空文字・改行を含む版）、必須キー欠落、型違い（int・bool・None）、params の型違い（list・None）、余分なキーの無視、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_data_version_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["形が正しい版で ok が True と空の problems になることを確かめる","形が不正な版で ok が False と問題の一覧になることを確かめる","境界の版（v1・v0・先頭 0・空文字・改行を含む）の結果を確かめる","version が無い時、params が省略された時に ValueError になることを確かめる","version の型が違う時（int・bool・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","余分なキーが無視されることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_data_version_check as wire


class TestWireDataVersionCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 形が正しい版（v12）なら ok が True で問題の一覧は空になる
    def test_run_accepts_valid_version(self):
        result = wire.run({"version": "v12"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 先頭 v の無い版は ok が False になり、問題が一件入る
    def test_run_rejects_version_without_prefix(self):
        result = wire.run({"version": "12"})
        self.assertEqual(result, {"ok": False, "problems": ["版の形式が不正"]})

    # 境界: 最小の正しい版（v1）は合格になる
    def test_run_accepts_smallest_valid_version(self):
        result = wire.run({"version": "v1"})
        self.assertTrue(result["ok"])

    # 境界: v0 は 1 以上ではないので不合格になる
    def test_run_rejects_zero_version(self):
        result = wire.run({"version": "v0"})
        self.assertFalse(result["ok"])

    # 境界: 先頭に 0 を付けた版（v01）は不合格になる
    def test_run_rejects_leading_zero(self):
        result = wire.run({"version": "v01"})
        self.assertFalse(result["ok"])

    # 境界: 空文字は型は str なので ValueError ではなく不合格になる
    def test_run_empty_string_is_rejected_not_raised(self):
        result = wire.run({"version": ""})
        self.assertEqual(result, {"ok": False, "problems": ["版の形式が不正"]})

    # 境界: 末尾に改行を含む版は全体一致しないので不合格になる
    def test_run_rejects_trailing_newline(self):
        result = wire.run({"version": "v12\n"})
        self.assertFalse(result["ok"])

    # 省略: params を省略すると空の dict とみなされ、version が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（version）が無い時は ValueError にする
    def test_run_missing_version_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "v1"})

    # 型が違う時（version が str でない）は ValueError にする
    def test_run_non_str_version_raises_value_error(self):
        for bad in (12, 1.5, None, ["v1"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"version": bad})

    # 型が違う時（bool）は int ではないが str でもないので ValueError にする
    def test_run_bool_version_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"version": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["v1"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 余分なキーは無視され、version だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"version": "v3", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda version: True):
            out = wire.run({"version": "v1"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"version": "12"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_data_version_check_op")


if __name__ == "__main__":
    unittest.main()
