# wire_relpath_check の試験（unittest）。正常系（安全・不可）、境界（空・単独のドット）、範囲外（絶対パス・..）、params の省略・型違い、必須キー欠落、型違い（path が str でない）、非 dict の結果の包み、dict の結果のそのまま返却、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_relpath_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["相対パスが安全な時に {\"result\": True} になることを確かめる","絶対パスと .. を含む時に {\"result\": False} になることを確かめる","空の文字列と単独のドットを含む名前が安全と判定されることを確かめる","params を省略すると path が無いので ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","必須キー（path）が無い時に ValueError になることを確かめる","path が str でない時（数値・bool・None・list）に ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","関数の戻り値が dict の時はそのまま返ることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_relpath_check as wire


class TestWireRelpathCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 普通の相対パスは安全と判定され、result が True になる
    def test_run_returns_true_for_plain_relative_path(self):
        self.assertEqual(wire.run({"path": "a/b.txt"}), {"result": True})

    # 範囲外: 先頭が / の絶対パスは不可（False）になる
    def test_run_returns_false_for_absolute_path(self):
        self.assertEqual(wire.run({"path": "/etc/passwd"}), {"result": False})

    # 範囲外: .. を含むパスは不可（False）になる（先頭でも途中でも同じ）
    def test_run_returns_false_for_parent_reference(self):
        self.assertEqual(wire.run({"path": "../x"}), {"result": False})
        self.assertEqual(wire.run({"path": "a/../b"}), {"result": False})

    # 境界: 空の文字列は / で始まらず .. も無いので安全（True）と判定される
    def test_run_returns_true_for_empty_string(self):
        self.assertEqual(wire.run({"path": ""}), {"result": True})

    # 境界: 単独のドットや .hidden は .. ではないので安全（True）になる
    def test_run_returns_true_for_single_dot_names(self):
        self.assertEqual(wire.run({"path": "."}), {"result": True})
        self.assertEqual(wire.run({"path": ".hidden"}), {"result": True})

    # 省略: params を省略すると空の dict とみなされ、path が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（path）が無い時は ValueError にする
    def test_run_missing_path_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "a/b"})

    # 型が違う時（path が str でない）は ValueError にする（bool も str ではないので同じ扱い）
    def test_run_non_str_path_raises_value_error(self):
        for bad in (1, 1.5, None, ["a"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"path": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["a/b"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda path: "ok"):
            out = wire.run({"path": "a"})
        self.assertEqual(out, {"result": "ok"})

    # 戻り値が dict の時は包まず、そのまま返す
    def test_run_passes_through_dict_result(self):
        payload = {"safe": True}
        with mock.patch.object(wire, "_TARGET", lambda path: payload):
            out = wire.run({"path": "a"})
        self.assertIs(out, payload)

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"path": "../x", "extra": 1}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_relpath_check_op")


if __name__ == "__main__":
    unittest.main()
