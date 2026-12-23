# wire_mem_release_check の試験（unittest）。正常系（既知の方針）、範囲外（未知の方針は ok False で返す）、必須キー欠落、型違い（str 以外・bool）、params の型違い（list・None）、省略時の扱い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_mem_release_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["既知の方針（never・idle・always）で ok が True になることを確かめる","未知の方針で ok が False と問題文を含む結果になることを確かめる","必須キー（policy）が無い時に ValueError になることを確かめる","型が違う時（str 以外）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると policy が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_mem_release_check as wire


class TestWireMemReleaseCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 既知の方針 never は ok が True で problems が空の dict を返す
    def test_run_never_is_ok(self):
        result = wire.run({"policy": "never"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 既知の方針 idle と always も ok が True になる
    def test_run_idle_and_always_are_ok(self):
        for policy in ("idle", "always"):
            with self.subTest(policy=policy):
                result = wire.run({"policy": policy})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 未知の方針は例外にせず ok が False と問題文を含む dict を返す
    def test_run_unknown_policy_returns_not_ok(self):
        result = wire.run({"policy": "sometimes"})
        self.assertEqual(result, {"ok": False, "problems": ["未知の解放方針"]})

    # 境界: 大文字違いの方針は既知ではないので ok が False になる
    def test_run_policy_is_case_sensitive(self):
        result = wire.run({"policy": "Never"})
        self.assertFalse(result["ok"])

    # 境界: 空文字の方針は未知の方針として扱う
    def test_run_empty_policy_is_unknown(self):
        result = wire.run({"policy": ""})
        self.assertEqual(result, {"ok": False, "problems": ["未知の解放方針"]})

    # 省略: params を省略すると policy が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（policy）が無い時は ValueError にする
    def test_run_missing_policy_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "never"})

    # 型が違う時（str 以外）は ValueError にする
    def test_run_non_str_policy_raises_value_error(self):
        for bad in (1, 1.5, None, ["never"], {"policy": "never"}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"policy": bad})

    # 型が違う時（bool）も str ではないので ValueError にする
    def test_run_bool_policy_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"policy": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["never"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda policy: True):
            out = wire.run({"policy": "never"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"policy": "sometimes"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_mem_release_check_op")


if __name__ == "__main__":
    unittest.main()
