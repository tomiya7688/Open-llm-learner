import unittest

from neo_chat_history_trim_count import neo_chat_history_trim_count


class NeoChatHistoryTrimCountTest(unittest.TestCase):
    # 正常系: 超えた分の件数を返すことを確認する

    def test_returns_excess_count(self):
        self.assertEqual(neo_chat_history_trim_count(10, 4), 6)

    def test_returns_zero_when_within_keep_count(self):
        self.assertEqual(neo_chat_history_trim_count(4, 4), 0)
        self.assertEqual(neo_chat_history_trim_count(0, 1), 0)

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_invalid_ranges(self):
        with self.assertRaises(ValueError):
            neo_chat_history_trim_count(-1, 4)
        with self.assertRaises(ValueError):
            neo_chat_history_trim_count(4, 0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_chat_history_trim_count(True, 4)
        with self.assertRaises(TypeError):
            neo_chat_history_trim_count(4, 2.0)


if __name__ == "__main__":
    unittest.main()
