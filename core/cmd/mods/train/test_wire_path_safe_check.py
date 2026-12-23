# wire_path_safe_check の試験（unittest）。安全な相対パス、絶対パス・「..」・ドライブ指定・空・NUL の問題検出、必須キー欠落、型違い（path が str でない）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_path_safe_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["安全な相対パスで ok が True と problems の空一覧になることを確かめる","絶対パス（/ と \\ 始まり、ドライブ指定）で ok が False になることを確かめる","「..」・空・NUL の問題が検出されることを確かめる","必須キー（path）が無い時に ValueError になることを確かめる","型が違う時（path が str でない）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_path_safe_check as wire


class TestWirePathSafeCheck(unittest.TestCase):
    # {"責務":"run の正常系・問題検出・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 安全な相対パスなら ok が True で problems は空の一覧になる
    def test_run_safe_relative_path_is_ok(self):
        result = wire.run({"path": "data/a.txt"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: / で始まる絶対パスは ok が False になり、絶対パスの問題が一件入る
    def test_run_posix_absolute_path_is_not_ok(self):
        result = wire.run({"path": "/etc/passwd"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("絶対パス", result["problems"][0])

    # 範囲外: \ で始まるパスも絶対パスとして ok が False になる
    def test_run_backslash_absolute_path_is_not_ok(self):
        result = wire.run({"path": "\\share\\x"})
        self.assertFalse(result["ok"])
        self.assertIn("絶対パス", result["problems"][0])

    # 範囲外: ドライブ指定（C:）で始まるパスは絶対パスとして ok が False になる
    def test_run_drive_path_is_not_ok(self):
        result = wire.run({"path": "C:\\data"})
        self.assertFalse(result["ok"])
        self.assertIn("絶対パス", result["problems"][0])

    # 範囲外: 「..」を含むパスは ok が False になり、「..」の問題が入る
    def test_run_parent_reference_is_not_ok(self):
        result = wire.run({"path": "a/../b"})
        self.assertFalse(result["ok"])
        self.assertIn("..", result["problems"][0])

    # 境界: 空文字は ok が False になり、空の問題が入る
    def test_run_empty_path_is_not_ok(self):
        result = wire.run({"path": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["path が空です"])

    # 範囲外: NUL 文字を含むパスは ok が False になり、NUL の問題が入る
    def test_run_nul_character_is_not_ok(self):
        result = wire.run({"path": "a\x00b"})
        self.assertFalse(result["ok"])
        self.assertIn("NUL", result["problems"][0])

    # 範囲外: 複数の問題があれば、neo の順序どおりに問題が全部入る
    def test_run_collects_multiple_problems_in_order(self):
        result = wire.run({"path": "/a/../b"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)
        self.assertIn("絶対パス", result["problems"][0])
        self.assertIn("..", result["problems"][1])

    # 必須キー（path）が無い時は ValueError にする（params を省略した時も同じ）
    def test_run_missing_path_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "a.txt"})
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（path が str でない）は ValueError にする
    def test_run_non_str_path_raises_value_error(self):
        for bad in (1, 1.5, None, ["a"], b"a"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"path": bad})

    # 型が違う時（path が bool）は str ではないので ValueError にする
    def test_run_bool_path_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"path": True})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["a.txt"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda path: True):
            out = wire.run({"path": "a.txt"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"path": "/a/../b"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_path_safe_check_op")


if __name__ == "__main__":
    unittest.main()
