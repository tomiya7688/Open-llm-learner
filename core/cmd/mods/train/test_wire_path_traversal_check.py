# wire_path_traversal_check の試験（unittest）。安全な相対パス、外へ出るパス（..・絶対パス・区切りの違い）、境界（..を含まない名前）、必須キー欠落、型違い、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_path_traversal_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["安全な相対パスで ok が True になることを確かめる","「..」を含むパスで ok が False と問題の一件になることを確かめる","先頭が / や \\ の絶対パスで ok が False になることを確かめる","\\ 区切りの「..」も外へ出るとして検出することを確かめる","「..」を要素として含まない名前（a..b）は ok になることを確かめる","必須キー（rel_path）が無い時に ValueError になることを確かめる","型が違う時（str 以外・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_path_traversal_check as wire

# neo 側が違反時に入れる文言（期待値の照合用）
_PROBLEM = "パスが外へ出る"


class TestWirePathTraversalCheck(unittest.TestCase):
    # {"責務":"run の正常系・外へ出るパス・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 外へ出ない相対パスは ok が True で problems が空になる
    def test_run_safe_relative_path_is_ok(self):
        result = wire.run({"rel_path": "data/out/file.txt"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 「..」の要素を含むパスは ok が False で問題の文言が一件入る
    def test_run_parent_traversal_is_detected(self):
        result = wire.run({"rel_path": "../secret.txt"})
        self.assertEqual(result, {"ok": False, "problems": [_PROBLEM]})

    # 範囲外: 途中に「..」を含むパスも外へ出るとして検出する
    def test_run_inner_parent_traversal_is_detected(self):
        result = wire.run({"rel_path": "a/b/../../c"})
        self.assertEqual(result, {"ok": False, "problems": [_PROBLEM]})

    # 範囲外: 先頭が / の絶対パスは ok が False になる
    def test_run_absolute_path_is_detected(self):
        result = wire.run({"rel_path": "/etc/passwd"})
        self.assertEqual(result, {"ok": False, "problems": [_PROBLEM]})

    # 範囲外: \ 区切りの「..」も / と同じく外へ出るとして検出する
    def test_run_backslash_traversal_is_detected(self):
        result = wire.run({"rel_path": "a\\..\\b"})
        self.assertEqual(result, {"ok": False, "problems": [_PROBLEM]})

    # 範囲外: 先頭が \ の絶対パスも ok が False になる
    def test_run_backslash_absolute_path_is_detected(self):
        result = wire.run({"rel_path": "\\windows\\system.ini"})
        self.assertEqual(result, {"ok": False, "problems": [_PROBLEM]})

    # 境界: 「..」を要素として含まない名前（a..b）は外へ出ないとして ok が True になる
    def test_run_dots_inside_name_is_ok(self):
        result = wire.run({"rel_path": "a..b/c"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、rel_path が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（rel_path）が無い時は ValueError にする
    def test_run_missing_rel_path_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "a.txt"})

    # 型が違う時（str 以外）は ValueError にする
    def test_run_non_str_rel_path_raises_value_error(self):
        for bad in (1, None, ["a"], b"a.txt"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"rel_path": bad})

    # 型が違う時（bool）は int と同じく str の型違いとして ValueError にする
    def test_run_bool_rel_path_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"rel_path": True})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"rel_path": "a.txt"}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda rel_path: ["検査: 問題なし"]):
            out = wire.run({"rel_path": "a.txt"})
        self.assertEqual(out, {"result": ["検査: 問題なし"]})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"rel_path": "../x"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_path_traversal_check_op")


if __name__ == "__main__":
    unittest.main()
