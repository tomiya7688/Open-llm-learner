import unittest

from neo_chat_speed_tps_check import neo_chat_speed_tps_check


class TestNeoChatSpeedTpsCheck(unittest.TestCase):
    # 正常系: 範囲内の速さは ok
    def test_in_range_is_ok(self):
        self.assertEqual(neo_chat_speed_tps_check(25.5), {"ok": True, "problems": []})

    # 境界: 0.1 と 1000.0 は ok
    def test_boundaries_are_ok(self):
        self.assertTrue(neo_chat_speed_tps_check(0.1)["ok"])
        self.assertTrue(neo_chat_speed_tps_check(1000.0)["ok"])

    # 範囲外: 下限未満と上限超えは problems に入る
    def test_out_of_range_has_problem(self):
        self.assertFalse(neo_chat_speed_tps_check(0.0999)["ok"])
        self.assertFalse(neo_chat_speed_tps_check(1000.5)["ok"])
        self.assertEqual(len(neo_chat_speed_tps_check(0.0)["problems"]), 1)

    # 型違い: int と bool は TypeError
    def test_int_and_bool_raise_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_speed_tps_check(10)
        with self.assertRaises(TypeError):
            neo_chat_speed_tps_check(True)

    # 型違い: 文字列は TypeError
    def test_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_speed_tps_check("10.0")


if __name__ == "__main__":
    unittest.main()
