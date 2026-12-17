import unittest

from neo_schedule_slot_check import neo_schedule_slot_check


class NeoScheduleSlotCheckTest(unittest.TestCase):
    # 正常系: 有効な時間帯と不正な時間帯の判定を確認する

    def test_daytime_slot_is_ok(self):
        self.assertEqual(neo_schedule_slot_check(9, 17), {"ok": True, "problems": []})

    def test_full_range_slot_is_ok(self):
        self.assertEqual(neo_schedule_slot_check(0, 23), {"ok": True, "problems": []})

    def test_overnight_slot_is_ok(self):
        self.assertEqual(neo_schedule_slot_check(23, 0), {"ok": True, "problems": []})

    def test_adjacent_hours_are_ok(self):
        self.assertTrue(neo_schedule_slot_check(8, 9)["ok"])

    def test_same_hour_is_not_ok(self):
        self.assertEqual(
            neo_schedule_slot_check(5, 5),
            {"ok": False, "problems": ["開始と終了が同じ"]},
        )

    def test_midnight_same_is_not_ok(self):
        self.assertFalse(neo_schedule_slot_check(0, 0)["ok"])

    def test_noon_same_is_not_ok(self):
        self.assertFalse(neo_schedule_slot_check(12, 12)["ok"])

    def test_returns_dict_with_two_keys(self):
        result = neo_schedule_slot_check(1, 2)
        self.assertEqual(set(result.keys()), {"ok", "problems"})

    # 拒否系: 範囲外と型違いを確認する

    def test_start_above_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_schedule_slot_check(24, 1)

    def test_start_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_schedule_slot_check(-1, 3)

    def test_end_above_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_schedule_slot_check(1, 24)

    def test_end_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_schedule_slot_check(3, -1)

    def test_bool_start_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_schedule_slot_check(True, 3)

    def test_bool_end_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_schedule_slot_check(3, False)

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_schedule_slot_check(1.0, 3)

    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_schedule_slot_check("1", 3)

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_schedule_slot_check(None, 3)


if __name__ == "__main__":
    unittest.main()
