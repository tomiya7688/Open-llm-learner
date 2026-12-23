# wire_int_range_check の試験（unittest）。正常系（範囲内）、範囲外（下限未満・上限超過）、境界（下限と上限を含む）、low > high の ValueError、必須キー欠落、型違い（bool・float・str）、params の型違い（list・None）、非 dict の結果の包み、余分なキーの無視、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_int_range_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True・problems が空になることを確かめる","下限未満・上限超過で problems に一件入ることを確かめる","下限と上限ちょうどの値が範囲内になることを確かめる","low > high の時に neo 側の ValueError になることを確かめる","必須キー（value・low・high）が無い時に ValueError になることを確かめる","型が違う時（bool・float・str）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","余分なキーが無視されることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_int_range_check as wire


class TestWireIntRangeCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の値なら ok が True で problems が空になる
    def test_run_in_range_is_ok(self):
        result = wire.run({"value": 5, "low": 1, "high": 10})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 下限未満なら ok が False で、下限未満の説明が一件入る
    def test_run_below_low_reports_problem(self):
        result = wire.run({"value": 0, "low": 1, "high": 10})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["value 0 は下限 1 未満です"])

    # 範囲外: 上限超過なら ok が False で、上限超過の説明が一件入る
    def test_run_above_high_reports_problem(self):
        result = wire.run({"value": 11, "low": 1, "high": 10})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["value 11 は上限 10 を超えています"])

    # 境界: 下限ちょうどと上限ちょうどは、両端を含むので範囲内になる
    def test_run_bounds_are_inclusive(self):
        for value in (1, 10):
            with self.subTest(value=value):
                result = wire.run({"value": value, "low": 1, "high": 10})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: low と high が同じ値なら、その値だけが範囲内になる
    def test_run_single_point_range(self):
        self.assertTrue(wire.run({"value": 3, "low": 3, "high": 3})["ok"])
        self.assertFalse(wire.run({"value": 4, "low": 3, "high": 3})["ok"])

    # 矛盾: low が high より大きい時は neo 側の ValueError がそのまま出る
    def test_run_low_greater_than_high_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"value": 1, "low": 5, "high": 2})

    # 省略: params を省略すると空の dict とみなされ、value が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（value・low・high）のどれかが無い時は ValueError にする
    def test_run_missing_key_raises_value_error(self):
        full = {"value": 5, "low": 1, "high": 10}
        for key in ("value", "low", "high"):
            with self.subTest(missing=key):
                params = {k: v for k, v in full.items() if k != key}
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 型が違う時（bool を含む）は ValueError にする
    def test_run_bool_raises_value_error(self):
        full = {"value": 5, "low": 1, "high": 10}
        for key in ("value", "low", "high"):
            with self.subTest(bool_key=key):
                params = dict(full, **{key: True})
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 型が違う時（float・str）は ValueError にする
    def test_run_non_int_raises_value_error(self):
        for bad in (1.5, "5", None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"value": bad, "low": 1, "high": 10})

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

    # 余分なキーは無視され、関数の引数として渡されない
    def test_run_ignores_extra_keys(self):
        result = wire.run({"value": 5, "low": 1, "high": 10, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"value": 0, "low": 1, "high": 10}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_int_range_check_op")


if __name__ == "__main__":
    unittest.main()
