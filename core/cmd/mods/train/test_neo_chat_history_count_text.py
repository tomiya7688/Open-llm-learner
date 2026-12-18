import unittest

from neo_chat_history_count_text import neo_chat_history_count_text


class NeoChatHistoryCountTextTest(unittest.TestCase):
    # 0 のときは「履歴なし」になること
    def test_zero(self):
        self.assertEqual(neo_chat_history_count_text(0), "履歴なし")

    # 1 以上のときは「履歴 N 件」になること
    def test_positive(self):
        self.assertEqual(neo_chat_history_count_text(1), "履歴 1 件")
        self.assertEqual(neo_chat_history_count_text(42), "履歴 42 件")

    # int 以外（bool を含む）は TypeError になること
    def test_type_error(self):
        for bad in (True, False, 1.0, "3", None):
            with self.assertRaises(TypeError):
                neo_chat_history_count_text(bad)

    # 負数は ValueError になること
    def test_negative_raises(self):
        with self.assertRaises(ValueError):
            neo_chat_history_count_text(-1)


if __name__ == "__main__":
    unittest.main()
