# wire_epoch_count_check の試験（unittest）。正常系（範囲内）、境界（1 と 1000）、範囲外（0 と 1001）、必須キー欠落、型違い（文字列・float・bool・None）、params の型違い（list・None）、省略時の扱い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_epoch_count_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True になることを確かめる","境界の 1 と 1000 が範囲内になることを確かめる","範囲外の 0 と 1001 が ok False と理由 1 件になることを確かめる","必須キー（value）が無い時に ValueError になることを確かめる","型が違う時（文字列・float・bool・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","省略時は空の dict とみなされ、value が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_epoch_count_check as wire


class TestWireEpochCountCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内（10）の値は ok が True で problems が空の dict を返す
    def test_run_in_range_returns_ok(self):
        result = wire.run({"value": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限 1 は範囲内として ok が True になる
    def test_run_lower_bound_is_ok(self):
        self.assertEqual(wire.run({"value": 1}), {"ok": True, "problems": []})

    # 境界: 上限 1000 は範囲内として ok が True になる
    def test_run_upper_bound_is_ok(self):
        self.assertEqual(wire.run({"value": 1000}), {"ok": True, "problems": []})

    # 範囲外: 0 は 1 未満のため ok が False になり、理由が一件入る
    def test_run_zero_reports_lower_problem(self):
        result = wire.run({"value": 0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("1 以上", result["problems"][0])

    # 範囲外: 1001 は 1000 を超えるため ok が False になり、理由が一件入る
    def test_run_over_upper_bound_reports_problem(self):
        result = wire.run({"value": 1001})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("1000 以下", result["problems"][0])

    # 範囲外: 負の値も例外にならず、ok False と理由を返す
    def test_run_negative_value_is_reported_not_raised(self):
        result = wire.run({"value": -5})
        self.assertFalse(result["ok"])
        self.assertIn("-5", result["problems"][0])

    # 必須キー（value）が無い時は ValueError にする
    def test_run_missing_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 10})

    # 型が違う時（文字列・float・None）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("10", 10.0, None, [10]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"value": bad})

    # 型が違う時（bool）は int の型違いとして ValueError にする（True を 1 とみなさない）
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"value": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"value": 10}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 省略: params を省略すると空の dict とみなされ、value が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda value: True):
            out = wire.run({"value": 10})
        self.assertEqual(out, {"result": True})

    # neo の dict の戻り値は包まずにそのまま返す（余分なキーを足さない）
    def test_run_returns_dict_result_unwrapped(self):
        with mock.patch.object(wire, "_TARGET", lambda value: {"ok": True, "problems": []}):
            out = wire.run({"value": 10})
        self.assertEqual(out, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"value": 1001}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_epoch_count_check_op")


if __name__ == "__main__":
    unittest.main()
