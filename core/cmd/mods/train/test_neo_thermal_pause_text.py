# neo_thermal_pause_text（U9107）の試験。標準ライブラリの unittest だけを使う。
import unittest

from neo_thermal_pause_text import thermal_pause_text


class ThermalPauseTextTest(unittest.TestCase):
    # 文言の切り替え、境界、型と NaN の拒否を試験する

    # 試験名: 温度が上限未満なら正常の文言になる
    def test_below_limit_is_normal(self):
        self.assertEqual(thermal_pause_text(80.0, 60.0), "温度は正常")

    # 試験名: 上限ちょうどは一時停止の文言になる
    def test_equal_to_limit_pauses(self):
        self.assertEqual(thermal_pause_text(80.0, 80.0), "温度が高いので一時停止")

    # 試験名: 上限を超えた時も一時停止の文言になる
    def test_above_limit_pauses(self):
        self.assertEqual(thermal_pause_text(80, 90.5), "温度が高いので一時停止")

    # 試験名: bool・文字列は TypeError になる
    def test_wrong_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            thermal_pause_text(True, 60.0)
        with self.assertRaises(TypeError):
            thermal_pause_text(80.0, "60")

    # 試験名: NaN は ValueError になる
    def test_nan_raises_value_error(self):
        with self.assertRaises(ValueError):
            thermal_pause_text(80.0, float("nan"))


if __name__ == "__main__":
    unittest.main()
