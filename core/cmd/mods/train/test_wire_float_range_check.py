# wire_float_range_check の試験（unittest）。正常系（範囲内）、境界（下限・上限を含む）、範囲外（下限未満・上限超過）、NaN の値、int の受け入れ、bool と文字列の型違い、必須キー欠落、境界の NaN と low > high、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_float_range_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の値で ok が True になることを確かめる","下限と上限ちょうどの値が範囲に入ることを確かめる","下限未満と上限超過で problems が一件になることを確かめる","NaN の値が問題として返ることを確かめる","int の値と int の境界を受け入れることを確かめる","bool や文字列の値・境界で ValueError になることを確かめる","必須キーが無い時に ValueError になることを確かめる","境界の NaN と low > high で neo 側の ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_float_range_check as wire


class TestWireFloatRangeCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内の値なら ok が True で problems は空の一覧
    def test_run_in_range_is_ok(self):
        result = wire.run({"value": 2.5, "low": 1.0, "high": 5.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 下限と上限ちょうどの値は範囲に含むので ok が True になる
    def test_run_boundaries_are_inclusive(self):
        for value in (1.0, 5.0):
            with self.subTest(value=value):
                result = wire.run({"value": value, "low": 1.0, "high": 5.0})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 下限未満は問題が一件になり ok が False になる
    def test_run_below_low_is_problem(self):
        result = wire.run({"value": 0.5, "low": 1.0, "high": 5.0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("下限", result["problems"][0])

    # 範囲外: 上限超過は問題が一件になり ok が False になる
    def test_run_above_high_is_problem(self):
        result = wire.run({"value": 5.5, "low": 1.0, "high": 5.0})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("上限", result["problems"][0])

    # 範囲外: NaN の値は比較せずに問題として返る
    def test_run_nan_value_is_problem(self):
        result = wire.run({"value": float("nan"), "low": 1.0, "high": 5.0})
        self.assertEqual(result, {"ok": False, "problems": ["value が NaN です"]})

    # 受け入れ: int の値は float に直して検査され、範囲内なら ok が True になる
    def test_run_accepts_int_value(self):
        result = wire.run({"value": 3, "low": 1.0, "high": 5.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 受け入れ: int の境界は float に直して渡され、範囲内なら ok が True になる
    def test_run_accepts_int_bounds(self):
        result = wire.run({"value": 2.5, "low": 1, "high": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 型違い: bool の値は数値として扱わず ValueError にする
    def test_run_bool_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"value": True, "low": 0.0, "high": 1.0})

    # 型違い: bool の境界や文字列の値は ValueError にする
    def test_run_bad_types_raise_value_error(self):
        bad_cases = [
            {"value": 1.0, "low": True, "high": 2.0},
            {"value": 1.0, "low": 0.0, "high": False},
            {"value": "1.0", "low": 0.0, "high": 2.0},
            {"value": 1.0, "low": "0.0", "high": 2.0},
        ]
        for params in bad_cases:
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 必須キー（value・low・high のいずれか）が無い時は ValueError にする
    def test_run_missing_key_raises_value_error(self):
        for missing in ("value", "low", "high"):
            with self.subTest(missing=missing):
                params = {"value": 1.0, "low": 0.0, "high": 2.0}
                del params[missing]
                with self.assertRaises(ValueError):
                    wire.run(params)

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 境界の NaN や low > high は neo 側の ValueError がそのまま出る
    def test_run_invalid_bounds_raise_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"value": 1.0, "low": float("nan"), "high": 2.0})
        with self.assertRaises(ValueError):
            wire.run({"value": 1.0, "low": 3.0, "high": 2.0})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([1.0, 0.0, 2.0])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda value, low, high: True):
            out = wire.run({"value": 1.0, "low": 0.0, "high": 2.0})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない（int の値を float に直しても元の dict は変えない）
    def test_run_does_not_modify_params(self):
        params = {"value": 3, "low": 1, "high": 5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_float_range_check_op")


if __name__ == "__main__":
    unittest.main()
