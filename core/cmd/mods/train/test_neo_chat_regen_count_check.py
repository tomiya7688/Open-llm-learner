import unittest

from neo_chat_regen_count_check import neo_chat_regen_count_check


class TestNeoChatRegenCountCheck(unittest.TestCase):
    # 正常系: 0 と 20 を含む範囲内は ok で problems は空
    def test_in_range_is_ok(self):
        for value in (0, 1, 10, 20):
            self.assertEqual(neo_chat_regen_count_check(value), {"ok": True, "problems": []})

    # 境界: 20 を超えると ok が False で problems に 1 件入る
    def test_over_limit_reports_problem(self):
        for value in (21, 100):
            result = neo_chat_regen_count_check(value)
            self.assertFalse(result["ok"])
            self.assertEqual(len(result["problems"]), 1)

    # 境界: 0 未満も範囲外として problems に入る
    def test_below_minimum_reports_problem(self):
        result = neo_chat_regen_count_check(-1)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 型エラー: bool・float・str は TypeError（bool は int として扱わない）
    def test_type_errors(self):
        for value in (True, False, 1.0, "1"):
            with self.assertRaises(TypeError):
                neo_chat_regen_count_check(value)


if __name__ == "__main__":
    unittest.main()
