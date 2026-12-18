import unittest

from neo_chat_history_count_check import neo_chat_history_count_check


class NeoChatHistoryCountCheckTest(unittest.TestCase):
    # 0 以上 5000 以下は ok になること
    def test_in_range_ok(self):
        self.assertEqual(neo_chat_history_count_check(0), {"ok": True, "problems": []})
        self.assertEqual(neo_chat_history_count_check(5000), {"ok": True, "problems": []})

    # 5000 を超えたら problems に入ること
    def test_over_limit_has_problem(self):
        result = neo_chat_history_count_check(5001)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # int 以外（bool を含む）は TypeError になること
    def test_type_error(self):
        for bad in (True, 1.5, "10", None):
            with self.assertRaises(TypeError):
                neo_chat_history_count_check(bad)

    # 負数は ValueError になること
    def test_negative_raises(self):
        with self.assertRaises(ValueError):
            neo_chat_history_count_check(-1)


if __name__ == "__main__":
    unittest.main()
