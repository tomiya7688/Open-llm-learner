# neo_settings_value_range_check（U9085）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"設定値の範囲検査の正常系、両端、型と範囲のエラーを試験する"}}
import unittest

from neo_settings_value_range_check import neo_settings_value_range_check


class NeoSettingsValueRangeCheckTest(unittest.TestCase):
    # {"責務":{"NeoSettingsValueRangeCheckTest":"設定値の範囲検査の結果と拒否する入力を試験する"}}

    # 試験名: 範囲の中の値は ok になる
    def test_inside_range_is_ok(self):
        self.assertEqual(neo_settings_value_range_check(0.5, 0.0, 1.0), {"ok": True, "problems": []})

    # 試験名: 下限ちょうどと上限ちょうどは両端を含むので ok
    def test_both_ends_are_included(self):
        self.assertTrue(neo_settings_value_range_check(0.0, 0.0, 1.0)["ok"])
        self.assertTrue(neo_settings_value_range_check(1.0, 0.0, 1.0)["ok"])

    # 試験名: 範囲の外は「値が範囲外」になる
    def test_outside_range_is_problem(self):
        below = neo_settings_value_range_check(-0.1, 0.0, 1.0)
        above = neo_settings_value_range_check(1.1, 0.0, 1.0)
        self.assertFalse(below["ok"])
        self.assertEqual(below["problems"], ["値が範囲外"])
        self.assertEqual(above["problems"], ["値が範囲外"])

    # 試験名: 下限と上限が同じ値なら、その値だけ ok
    def test_degenerate_range(self):
        self.assertTrue(neo_settings_value_range_check(2.0, 2.0, 2.0)["ok"])
        self.assertFalse(neo_settings_value_range_check(2.1, 2.0, 2.0)["ok"])

    # 試験名: int や bool、文字列は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_settings_value_range_check(1, 0.0, 2.0)
        with self.assertRaises(TypeError):
            neo_settings_value_range_check(True, 0.0, 2.0)
        with self.assertRaises(TypeError):
            neo_settings_value_range_check(1.0, 0, 2.0)
        with self.assertRaises(TypeError):
            neo_settings_value_range_check("1.0", 0.0, 2.0)

    # 試験名: 下限が上限より大きい時は ValueError
    def test_reversed_range_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_settings_value_range_check(1.0, 2.0, 1.0)


if __name__ == "__main__":
    unittest.main()
