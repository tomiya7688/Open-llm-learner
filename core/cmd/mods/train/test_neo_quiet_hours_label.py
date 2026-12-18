import unittest

from neo_quiet_hours_label import neo_quiet_hours_label


class NeoQuietHoursLabelTest(unittest.TestCase):
    # 正常系: 日をまたがない区間と日をまたぐ区間の両方を確認する

    def test_same_day_range(self):
        self.assertEqual(neo_quiet_hours_label(9, 17, 9), "静かな時間")
        self.assertEqual(neo_quiet_hours_label(9, 17, 16), "静かな時間")
        self.assertEqual(neo_quiet_hours_label(9, 17, 17), "通常")
        self.assertEqual(neo_quiet_hours_label(9, 17, 8), "通常")

    def test_range_crossing_midnight(self):
        self.assertEqual(neo_quiet_hours_label(22, 7, 23), "静かな時間")
        self.assertEqual(neo_quiet_hours_label(22, 7, 0), "静かな時間")
        self.assertEqual(neo_quiet_hours_label(22, 7, 6), "静かな時間")
        self.assertEqual(neo_quiet_hours_label(22, 7, 7), "通常")
        self.assertEqual(neo_quiet_hours_label(22, 7, 12), "通常")

    def test_equal_start_and_end_is_always_normal(self):
        self.assertEqual(neo_quiet_hours_label(5, 5, 5), "通常")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_out_of_range_hours(self):
        with self.assertRaises(ValueError):
            neo_quiet_hours_label(-1, 7, 3)
        with self.assertRaises(ValueError):
            neo_quiet_hours_label(22, 24, 3)
        with self.assertRaises(ValueError):
            neo_quiet_hours_label(22, 7, 23 + 1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_quiet_hours_label(True, 7, 3)
        with self.assertRaises(TypeError):
            neo_quiet_hours_label(22, 7.0, 3)
        with self.assertRaises(TypeError):
            neo_quiet_hours_label(22, 7, "3")


if __name__ == "__main__":
    unittest.main()
