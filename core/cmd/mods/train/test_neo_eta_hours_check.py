"""neo_eta_hours_check の試験。正常系と拒否系を確かめる。"""

import unittest

from neo_eta_hours_check import check_eta_hours


class TestCheckEtaHours(unittest.TestCase):
    # 正常系: 0 時間は ok
    def test_zero_is_ok(self):
        self.assertEqual(check_eta_hours(0.0), {"ok": True, "problems": []})

    # 正常系: 1 時間は ok
    def test_small_value_is_ok(self):
        self.assertTrue(check_eta_hours(1.5)["ok"])

    # 正常系: ちょうど 240 時間は ok（上限を含む）
    def test_exact_limit_is_ok(self):
        self.assertEqual(check_eta_hours(240.0), {"ok": True, "problems": []})

    # 正常系: 240 時間未満は ok
    def test_below_limit_is_ok(self):
        self.assertTrue(check_eta_hours(239.99)["ok"])

    # 正常系: int の 100 は ok
    def test_int_value_is_ok(self):
        self.assertTrue(check_eta_hours(100)["ok"])

    # 正常系: int の 240 は ok
    def test_int_limit_is_ok(self):
        self.assertTrue(check_eta_hours(240)["ok"])

    # 正常系: 240 時間を超えると問題の文言が入ること
    def test_over_limit_message(self):
        self.assertEqual(check_eta_hours(240.5)["problems"], ["残り時間が長すぎる"])

    # 正常系: 超過時は ok が False になること
    def test_over_limit_not_ok(self):
        self.assertFalse(check_eta_hours(1000.0)["ok"])

    # 拒否系: 負の値は ValueError
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            check_eta_hours(-0.1)

    # 拒否系: inf は ValueError
    def test_inf_raises_value_error(self):
        with self.assertRaises(ValueError):
            check_eta_hours(float("inf"))

    # 拒否系: nan は ValueError
    def test_nan_raises_value_error(self):
        with self.assertRaises(ValueError):
            check_eta_hours(float("nan"))

    # 拒否系: bool は TypeError
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_eta_hours(True)

    # 拒否系: 文字列は TypeError
    def test_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_eta_hours("10")

    # 拒否系: None は TypeError
    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_eta_hours(None)

    # 拒否系: list は TypeError
    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_eta_hours([10.0])

    # 拒否系: dict は TypeError
    def test_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_eta_hours({"h": 10.0})


if __name__ == "__main__":
    unittest.main()
