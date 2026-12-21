# wire_data_token_count_check の試験（unittest）。正常系（0 と上限の境界）、範囲外（負数・上限超え）、必須キー欠落、型違い（bool・float・str・None）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_data_token_count_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内（0）で ok が True、problems が空になることを確かめる","上限（10^12）ちょうどは ok、上限を一つ超えると ok が False になることを確かめる","負数は ok が False になることを確かめる","params を省略すると count が無いので ValueError になることを確かめる","必須キー（count）が無い時に ValueError になることを確かめる","bool・float・str・None の時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_data_token_count_check as wire

# 上限の値（neo 側と同じ 10^12）
_MAX = 10**12


class TestWireDataTokenCountCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 0 は範囲内なので ok が True、problems は空になる
    def test_run_zero_is_ok(self):
        result = wire.run({"count": 0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限ちょうど（10^12）は範囲内なので ok が True になる
    def test_run_upper_bound_is_ok(self):
        result = wire.run({"count": _MAX})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 上限を一つ超えると ok が False になり、問題が一件入る
    def test_run_over_upper_bound_is_not_ok(self):
        result = wire.run({"count": _MAX + 1})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 負数は ok が False になる
    def test_run_negative_is_not_ok(self):
        result = wire.run({"count": -1})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["トークンの数が 0 以上 10^12 以下ではない"])

    # 省略: params を省略すると count が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（count）が無い時は ValueError にする
    def test_run_missing_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1})

    # 型違い: bool（True・False）は int の型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad})

    # 型違い: float・str・None は ValueError にする
    def test_run_non_int_raises_value_error(self):
        for bad in (1.5, "10", None, [1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"count": 1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda count: 42):
            out = wire.run({"count": 1})
        self.assertEqual(out, {"result": 42})

    # 戻り値が dict の時はそのまま返し、二重に包まない
    def test_run_returns_dict_unwrapped(self):
        with mock.patch.object(wire, "_TARGET", lambda count: {"ok": True, "problems": []}):
            out = wire.run({"count": 1})
        self.assertEqual(out, {"ok": True, "problems": []})

    # 余分なキーは無視され、count だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"count": 5, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"count": _MAX + 1}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_data_token_count_check_op")


if __name__ == "__main__":
    unittest.main()
