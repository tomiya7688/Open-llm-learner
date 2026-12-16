"""pressure_convert の試験（U4623）。試験名: 一度 kPa に直してから換算先へ直す。"""
import unittest

from pressure_convert import convert_pressure


class TestPressureConvert(unittest.TestCase):
    # 一度 kPa に直してから換算先へ直す
    def test_same_unit_is_unchanged(self):
        self.assertEqual(convert_pressure(250, "kPa", "kPa"), 250)

    def test_bar_to_kpa(self):
        self.assertAlmostEqual(convert_pressure(2.5, "bar", "kPa"), 250.0)

    def test_kpa_to_bar(self):
        self.assertAlmostEqual(convert_pressure(250, "kPa", "bar"), 2.5)

    def test_psi_round_trip_through_kpa(self):
        psi = convert_pressure(100, "kPa", "psi")
        self.assertAlmostEqual(psi, 14.5037738, places=5)
        self.assertAlmostEqual(convert_pressure(psi, "psi", "kPa"), 100.0)

    def test_unknown_unit_rejected(self):
        with self.assertRaises(ValueError):
            convert_pressure(1, "atm", "kPa")
        with self.assertRaises(ValueError):
            convert_pressure(1, "kPa", "mmHg")
        with self.assertRaises(ValueError):
            convert_pressure(1, "KPA", "kPa")

    def test_value_must_be_finite_number(self):
        with self.assertRaises(ValueError):
            convert_pressure(float("inf"), "kPa", "bar")
        with self.assertRaises(ValueError):
            convert_pressure(True, "kPa", "bar")
        with self.assertRaises(ValueError):
            convert_pressure("1", "kPa", "bar")


if __name__ == "__main__":
    unittest.main()
