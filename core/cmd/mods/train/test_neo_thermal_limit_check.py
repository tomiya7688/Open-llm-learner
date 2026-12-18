# neo_thermal_limit_check（U9106）の試験。標準ライブラリの unittest だけを使う。
import unittest

from neo_thermal_limit_check import check_thermal_limit


class CheckThermalLimitTest(unittest.TestCase):
    # 温度と上限の検査、境界、型と NaN の拒否を試験する

    # 試験名: 温度が上限未満なら ok になる
    def test_below_limit_is_ok(self):
        self.assertEqual(check_thermal_limit(60.0, 80.0), {"ok": True, "problems": []})

    # 試験名: 上限ちょうどは温度が高いとして扱う
    def test_equal_to_limit_is_not_ok(self):
        result = check_thermal_limit(80.0, 80.0)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["温度が高い"])

    # 試験名: 上限を超えた時も温度が高いと記録する
    def test_above_limit_is_not_ok(self):
        result = check_thermal_limit(85.5, 80.0)
        self.assertIs(result["ok"], False)
        self.assertEqual(result["problems"], ["温度が高い"])

    # 試験名: int の値も数値として扱える
    def test_int_values_are_accepted(self):
        self.assertTrue(check_thermal_limit(60, 80)["ok"])

    # 試験名: bool・文字列・None は TypeError になる
    def test_wrong_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_thermal_limit(True, 80.0)
        with self.assertRaises(TypeError):
            check_thermal_limit(60.0, False)
        with self.assertRaises(TypeError):
            check_thermal_limit("60", 80.0)
        with self.assertRaises(TypeError):
            check_thermal_limit(60.0, None)

    # 試験名: NaN は ValueError になる
    def test_nan_raises_value_error(self):
        with self.assertRaises(ValueError):
            check_thermal_limit(float("nan"), 80.0)
        with self.assertRaises(ValueError):
            check_thermal_limit(60.0, float("nan"))


if __name__ == "__main__":
    unittest.main()
