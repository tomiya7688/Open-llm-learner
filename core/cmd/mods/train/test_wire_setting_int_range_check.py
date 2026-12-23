# wire_setting_int_range_check の試験（unittest）。正常系（範囲内・範囲外）、境界（下限・上限の値）、下限が上限より大きい時の ValueError、必須キー欠落、型違い（bool・float・str）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_setting_int_range_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True になることを確かめる","範囲外の値で「設定値が範囲外」の一件になることを確かめる","下限と上限の値がそれぞれ範囲内になることを確かめる","下限が上限より大きい時に neo 側の ValueError になることを確かめる","必須キー（value・low・high）が無い時に ValueError になることを確かめる","型が違う時（bool・float・str）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_setting_int_range_check as wire


class TestWireSettingIntRangeCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の値なら ok が True で problems は空になる
    def test_run_in_range_returns_ok(self):
        result = wire.run({"value": 5, "low": 1, "high": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 上限を超える値は「設定値が範囲外」の一件になる
    def test_run_above_range_reports_problem(self):
        result = wire.run({"value": 11, "low": 1, "high": 10})
        self.assertEqual(result, {"ok": False, "problems": ["設定値が範囲外"]})

    # 範囲外: 下限を下回る値は「設定値が範囲外」の一件になる
    def test_run_below_range_reports_problem(self):
        result = wire.run({"value": 0, "low": 1, "high": 10})
        self.assertEqual(result, {"ok": False, "problems": ["設定値が範囲外"]})

    # 境界: 下限と上限の値はどちらも範囲内として ok になる
    def test_run_boundaries_are_inclusive(self):
        for value in (1, 10):
            with self.subTest(value=value):
                result = wire.run({"value": value, "low": 1, "high": 10})
                self.assertTrue(result["ok"])
                self.assertEqual(result["problems"], [])

    # 境界: 下限と上限が同じ値の時、その値だけが範囲内になる
    def test_run_single_point_range(self):
        self.assertTrue(wire.run({"value": 3, "low": 3, "high": 3})["ok"])
        self.assertFalse(wire.run({"value": 4, "low": 3, "high": 3})["ok"])

    # 範囲の矛盾: 下限が上限より大きい時は neo 側の ValueError がそのまま出る
    def test_run_low_greater_than_high_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"value": 5, "low": 10, "high": 1})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（value・low・high）のどれかが無い時は ValueError にする
    def test_run_missing_key_raises_value_error(self):
        full = {"value": 5, "low": 1, "high": 10}
        for key in ("value", "low", "high"):
            with self.subTest(missing=key):
                partial = {k: v for k, v in full.items() if k != key}
                with self.assertRaises(ValueError):
                    wire.run(partial)

    # 型が違う時（bool・float・str）は ValueError にする。bool は整数として扱わない
    def test_run_wrong_type_raises_value_error(self):
        bad_values = (True, False, 1.5, "5", None)
        for bad in bad_values:
            for key in ("value", "low", "high"):
                with self.subTest(key=key, bad=bad):
                    params = {"value": 5, "low": 1, "high": 10}
                    params[key] = bad
                    with self.assertRaises(ValueError):
                        wire.run(params)

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([5, 1, 10])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda value, low, high: True):
            out = wire.run({"value": 5, "low": 1, "high": 10})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"value": 11, "low": 1, "high": 10}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_setting_int_range_check_op")


if __name__ == "__main__":
    unittest.main()
