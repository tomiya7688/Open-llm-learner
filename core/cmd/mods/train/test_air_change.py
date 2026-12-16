# air_change（U4615）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"換気回数の計算と拒否する入力を試験する"}}
import unittest

from air_change import air_changes_per_hour


class AirChangeTest(unittest.TestCase):
    # {"責務":{"AirChangeTest":"air_changes_per_hour の計算結果と拒否する入力を試験する"}}

    # 試験名: 換気量を容積で割る
    def test_divides_ventilation_by_volume(self):
        # 容積三十 m³ に一時間九十 m³ の換気なら 3.0 回/時、四十 m³ と十 m³/h なら 0.25 を丸めて 0.3 回/時
        self.assertEqual(air_changes_per_hour(30, 90), 3.0)
        self.assertEqual(air_changes_per_hour(40, 10), 0.3)
        self.assertEqual(air_changes_per_hour(30, 0), 0.0)

    # 容積が 0 以下の時は拒否する
    def test_rejects_non_positive_volume(self):
        with self.assertRaises(ValueError):
            air_changes_per_hour(0, 90)
        with self.assertRaises(ValueError):
            air_changes_per_hour(-30, 90)

    # 負の換気量や数値でない値は拒否する
    def test_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            air_changes_per_hour(30, -90)
        with self.assertRaises(ValueError):
            air_changes_per_hour("30", 90)
        with self.assertRaises(ValueError):
            air_changes_per_hour(30, True)
