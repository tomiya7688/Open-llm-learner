# 判断: 純粋関数の試験。副作用なし。
import unittest

from neo_chat_quiet_hours_check import neo_chat_quiet_hours_check


class NeoChatQuietHoursCheckTest(unittest.TestCase):
    # 試験: 境界値 0 と 23 を含む範囲内は ok
    def test_ok(self):
        self.assertEqual(neo_chat_quiet_hours_check(0, 23), {"ok": True, "problems": []})
        self.assertEqual(neo_chat_quiet_hours_check(22, 7), {"ok": True, "problems": []})

    # 試験: 範囲外は problems に入り、両方外れた時は両方を書く
    def test_out_of_range(self):
        result = neo_chat_quiet_hours_check(-1, 24)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)
        self.assertFalse(neo_chat_quiet_hours_check(23, 24)["ok"])

    # 試験: bool と非 int は TypeError
    def test_type_error(self):
        for bad in (True, 1.0, "1", None):
            with self.assertRaises(TypeError):
                neo_chat_quiet_hours_check(bad, 3)
            with self.assertRaises(TypeError):
                neo_chat_quiet_hours_check(3, bad)


if __name__ == "__main__":
    unittest.main()
