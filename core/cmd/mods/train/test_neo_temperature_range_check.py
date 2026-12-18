import unittest

from neo_temperature_range_check import neo_temperature_range_check


class NeoTemperatureRangeCheckTest(unittest.TestCase):
    # 正常系: 0.0 より大きく 2.0 以下は ok になることを確認する

    def test_accepts_inside_range(self):
        self.assertEqual(neo_temperature_range_check(0.7), {"ok": True, "problems": []})

    def test_accepts_upper_bound_and_just_above_zero(self):
        self.assertEqual(neo_temperature_range_check(2.0), {"ok": True, "problems": []})
        self.assertEqual(neo_temperature_range_check(0.0001), {"ok": True, "problems": []})

    # 範囲外: 0.0 と 2.0 超は problems に入ることを確認する

    def test_zero_is_out_of_range(self):
        self.assertEqual(
            neo_temperature_range_check(0.0),
            {"ok": False, "problems": ["温度の範囲外"]},
        )

    def test_above_two_is_out_of_range(self):
        self.assertEqual(
            neo_temperature_range_check(2.01),
            {"ok": False, "problems": ["温度の範囲外"]},
        )

    # 拒否系: 非有限と型違いを確認する

    def test_rejects_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_temperature_range_check(float("nan"))
        with self.assertRaises(ValueError):
            neo_temperature_range_check(float("inf"))

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_temperature_range_check(True)
        with self.assertRaises(TypeError):
            neo_temperature_range_check("0.7")


if __name__ == "__main__":
    unittest.main()
