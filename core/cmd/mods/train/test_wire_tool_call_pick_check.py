# wire_tool_call_pick_check の試験（unittest）。正常系（許可される・許可されない）、境界（空の許可一覧、大文字小文字や空白の区別）、必須キー欠落、型違い（tool_name・allowed・要素）、bool の扱い、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_tool_call_pick_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["許可の一覧に含まれる道具名で ok が True になることを確かめる","含まれない道具名で ok が False と problems の一件になることを確かめる","許可の一覧が空の時に ok が False になることを確かめる","大文字小文字と前後の空白を区別することを確かめる","必須キー（tool_name・allowed）が無い時に ValueError になることを確かめる","型が違う時（tool_name が str でない、allowed が list でない、要素が str でない）に ValueError になることを確かめる","bool が str や list の代わりにならないことを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_tool_call_pick_check as wire


class TestWireToolCallPickCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 許可の一覧に含まれる道具名なら ok が True で problems が空になる
    def test_run_allowed_tool_is_ok(self):
        result = wire.run({"tool_name": "read", "allowed": ["read", "write"]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 許可の一覧に無い道具名なら ok が False と「許可されていない道具」の一件になる
    def test_run_disallowed_tool_is_not_ok(self):
        result = wire.run({"tool_name": "delete", "allowed": ["read", "write"]})
        self.assertEqual(result, {"ok": False, "problems": ["許可されていない道具"]})

    # 境界: 許可の一覧が空なら、どの道具も許可されない
    def test_run_empty_allowed_list_is_not_ok(self):
        result = wire.run({"tool_name": "read", "allowed": []})
        self.assertEqual(result, {"ok": False, "problems": ["許可されていない道具"]})

    # 境界: 大文字小文字は区別する（Read は read と一致しない）
    def test_run_match_is_case_sensitive(self):
        result = wire.run({"tool_name": "Read", "allowed": ["read"]})
        self.assertFalse(result["ok"])

    # 境界: 前後の空白は区別する（" read" は read と一致しない）
    def test_run_match_keeps_whitespace(self):
        result = wire.run({"tool_name": " read", "allowed": ["read"]})
        self.assertFalse(result["ok"])

    # 必須キー（tool_name）が無い時は ValueError にする
    def test_run_missing_tool_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"allowed": ["read"]})

    # 必須キー（allowed）が無い時は ValueError にする
    def test_run_missing_allowed_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"tool_name": "read"})

    # 型が違う時（tool_name が str でない）は ValueError にする
    def test_run_non_str_tool_name_raises_value_error(self):
        for bad in (1, None, ["read"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"tool_name": bad, "allowed": ["read"]})

    # 型が違う時（allowed が list でない）は ValueError にする
    def test_run_non_list_allowed_raises_value_error(self):
        for bad in ("read", ("read",), None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"tool_name": "read", "allowed": bad})

    # 型が違う時（allowed の要素が str でない）は ValueError にする
    def test_run_non_str_element_raises_value_error(self):
        for bad in ([1], ["read", None], [["read"]]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"tool_name": "read", "allowed": bad})

    # bool は str の代わりにならない（tool_name が True の時は ValueError）
    def test_run_bool_tool_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"tool_name": True, "allowed": ["read"]})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"tool_name": "read", "allowed": ["read"]}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda tool_name, allowed: True):
            out = wire.run({"tool_name": "read", "allowed": ["read"]})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"tool_name": "delete", "allowed": ["read"]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_tool_call_pick_check_op")


if __name__ == "__main__":
    unittest.main()
