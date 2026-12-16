"""heart_rate_zone の試験（U4622）。試験名: 二百二十から年齢を引き、割合で範囲を出す。"""
import unittest

from heart_rate_zone import heart_rate_zones


class TestHeartRateZone(unittest.TestCase):
    # 二百二十から年齢を引き、割合で範囲を出す
    def test_max_and_range_from_ratios(self):
        # 年齢 30 は最大心拍数 190。下限 0.5、上限 0.8 で 95 と 152
        self.assertEqual(
            heart_rate_zones(30, 0.5, 0.8),
            {"最大心拍数": 190, "下限": 95, "上限": 152},
        )

    def test_max_is_220_minus_age(self):
        self.assertEqual(heart_rate_zones(10, 1, 1)["最大心拍数"], 210)
        self.assertEqual(heart_rate_zones(100, 1, 1)["最大心拍数"], 120)

    def test_round_half_up_to_integer(self):
        # 最大心拍数 200 に 0.125 を掛けると 25.0、0.3125 を掛けると 62.5 を四捨五入で 63
        result = heart_rate_zones(20, 0.125, 0.3125)
        self.assertEqual(result["下限"], 25)
        self.assertEqual(result["上限"], 63)

    def test_age_out_of_range_rejected(self):
        for bad in (9, 101):
            with self.assertRaises(ValueError):
                heart_rate_zones(bad, 0.5, 0.8)

    def test_age_must_be_int(self):
        with self.assertRaises(ValueError):
            heart_rate_zones(30.0, 0.5, 0.8)
        with self.assertRaises(ValueError):
            heart_rate_zones(True, 0.5, 0.8)

    def test_ratio_must_be_in_zero_to_one(self):
        with self.assertRaises(ValueError):
            heart_rate_zones(30, 0, 0.8)
        with self.assertRaises(ValueError):
            heart_rate_zones(30, 0.5, 1.2)

    def test_low_must_not_exceed_high(self):
        with self.assertRaises(ValueError):
            heart_rate_zones(30, 0.9, 0.5)


if __name__ == "__main__":
    unittest.main()
