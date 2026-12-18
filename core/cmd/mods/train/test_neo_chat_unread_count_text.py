# 判断: 純粋関数。副作用なし。
# neo_chat_unread_count_text の試験。外部への通信・I/O は行わない。
import unittest

from neo_chat_unread_count_text import unread_count_text


class UnreadCountTextTest(unittest.TestCase):
    # 0 は「未読なし」、1 以上は「未読 N 件」になることを確かめる。
    def test_zero_and_positive(self):
        self.assertEqual(unread_count_text(0), "未読なし")
        self.assertEqual(unread_count_text(1), "未読 1 件")
        self.assertEqual(unread_count_text(12), "未読 12 件")

    # 0 未満は ValueError になることを確かめる。
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            unread_count_text(-1)

    # int 以外（bool・float・str を含む）は TypeError になることを確かめる。
    def test_non_int_raises_type_error(self):
        for value in (True, 1.0, "3", None):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    unread_count_text(value)


if __name__ == "__main__":
    unittest.main()
