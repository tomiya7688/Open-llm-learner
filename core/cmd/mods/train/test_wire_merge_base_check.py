# wire_merge_base_check の試験（unittest）。正常系（一致・不一致）、文字列の完全一致の扱い、必須キー欠落、型違い（str 以外・bool）、params の型違い（list・None）、省略時、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_merge_base_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["基底が一致すると ok が True で problems が空になることを確かめる","基底が不一致だと ok が False で「基底が違う」の一件になることを確かめる","大文字小文字や前後の空白の違いも不一致になることを確かめる","必須キー（adapter_base_hash・current_base_hash）が無い時に ValueError になることを確かめる","型が違う時（str 以外・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_merge_base_check as wire


class TestWireMergeBaseCheck(unittest.TestCase):
    # {"責務":"run の正常系・不一致・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 基底が一致すると ok が True で problems が空の dict を返す
    def test_run_returns_ok_when_hashes_match(self):
        result = wire.run({"adapter_base_hash": "abc123", "current_base_hash": "abc123"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 基底が不一致なら ok が False で「基底が違う」を一件入れる
    def test_run_reports_problem_when_hashes_differ(self):
        result = wire.run({"adapter_base_hash": "abc123", "current_base_hash": "def456"})
        self.assertEqual(result, {"ok": False, "problems": ["基底が違う"]})

    # 境界: 表記の正規化は行わないので、大文字小文字の違いも不一致になる
    def test_run_case_difference_is_mismatch(self):
        result = wire.run({"adapter_base_hash": "ABC", "current_base_hash": "abc"})
        self.assertFalse(result["ok"])

    # 境界: 前後の空白の違いも不一致になる（文字列の完全一致）
    def test_run_whitespace_difference_is_mismatch(self):
        result = wire.run({"adapter_base_hash": "abc", "current_base_hash": "abc "})
        self.assertFalse(result["ok"])

    # 境界: 空文字同士は完全一致なので一致になる
    def test_run_empty_strings_match(self):
        result = wire.run({"adapter_base_hash": "", "current_base_hash": ""})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 余分なキーがあっても無視され、一致の判定は変わらない
    def test_run_ignores_extra_keys(self):
        result = wire.run({"adapter_base_hash": "a", "current_base_hash": "a", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（adapter_base_hash）が無い時は ValueError にする
    def test_run_missing_adapter_base_hash_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"current_base_hash": "abc"})

    # 必須キー（current_base_hash）が無い時は ValueError にする
    def test_run_missing_current_base_hash_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"adapter_base_hash": "abc"})

    # 型が違う時（str 以外）は ValueError にする
    def test_run_non_str_hash_raises_value_error(self):
        for bad in (1, 1.5, None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"adapter_base_hash": bad, "current_base_hash": "abc"})

    # 型が違う時（bool）は str 以外として ValueError にする
    def test_run_bool_hash_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"adapter_base_hash": True, "current_base_hash": "abc"})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["abc", "abc"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda adapter_base_hash, current_base_hash: True):
            out = wire.run({"adapter_base_hash": "a", "current_base_hash": "a"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"adapter_base_hash": "abc", "current_base_hash": "def"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_merge_base_check_op")


if __name__ == "__main__":
    unittest.main()
