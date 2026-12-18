import unittest

from neo_chat_pin_count_check import neo_chat_pin_count_check


class NeoChatPinCountCheckTest(unittest.TestCase):
    # 件数が上限以下なら ok になること
    def test_within_limit_ok(self):
        self.assertEqual(neo_chat_pin_count_check(0, 1), {"ok": True, "problems": []})
        self.assertEqual(neo_chat_pin_count_check(3, 3), {"ok": True, "problems": []})

    # 件数が上限を超えたら problems に入ること
    def test_over_limit_has_problem(self):
        result = neo_chat_pin_count_check(4, 3)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # int 以外（bool を含む）は TypeError になること
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_pin_count_check(True, 3)
        with self.assertRaises(TypeError):
            neo_chat_pin_count_check(1, 2.0)

    # 件数が負数、上限が 1 未満は ValueError になること
    def test_range_error(self):
        with self.assertRaises(ValueError):
            neo_chat_pin_count_check(-1, 3)
        with self.assertRaises(ValueError):
            neo_chat_pin_count_check(0, 0)


if __name__ == "__main__":
    unittest.main()
