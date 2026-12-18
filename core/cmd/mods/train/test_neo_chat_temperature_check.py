import unittest

from neo_chat_temperature_check import neo_chat_temperature_check


class TestNeoChatTemperatureCheck(unittest.TestCase):
    # 正常系: 範囲内の温度は ok
    def test_typical_is_ok(self):
        self.assertEqual(neo_chat_temperature_check(0.7), {"ok": True, "problems": []})

    def test_middle_is_ok(self):
        self.assertTrue(neo_chat_temperature_check(1.0)["ok"])

    # 境界: 両端 0.0 と 2.0 を含む
    def test_lower_bound_is_ok(self):
        self.assertTrue(neo_chat_temperature_check(0.0)["ok"])

    def test_upper_bound_is_ok(self):
        self.assertTrue(neo_chat_temperature_check(2.0)["ok"])

    def test_below_lower_bound_reports_problem(self):
        self.assertEqual(
            neo_chat_temperature_check(-0.01),
            {"ok": False, "problems": ["温度が範囲外"]},
        )

    def test_above_upper_bound_reports_problem(self):
        self.assertEqual(
            neo_chat_temperature_check(2.01),
            {"ok": False, "problems": ["温度が範囲外"]},
        )

    def test_infinity_reports_problem(self):
        self.assertFalse(neo_chat_temperature_check(float("inf"))["ok"])

    # 例外: NaN は ValueError
    def test_nan_rejected(self):
        with self.assertRaises(ValueError):
            neo_chat_temperature_check(float("nan"))

    # 型エラー: int、bool、str は TypeError
    def test_int_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_temperature_check(1)

    def test_bool_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_temperature_check(True)

    def test_str_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_temperature_check("0.5")


if __name__ == "__main__":
    unittest.main()
