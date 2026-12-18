# 判断: 純粋関数。副作用なし。
# neo_chat_timestamp_text の試験。外部への通信・I/O は行わない。
import unittest

from neo_chat_timestamp_text import timestamp_text


class TimestampTextTest(unittest.TestCase):
    # 0 秒と一日の中の代表的な時刻が正しく整形されることを確かめる。
    def test_within_one_day(self):
        self.assertEqual(timestamp_text(0), "00:00")
        self.assertEqual(timestamp_text(3661), "01:01")
        self.assertEqual(timestamp_text(86399), "23:59")

    # 86400 以上は 86400 で割った余りで求めることを確かめる。
    def test_wraps_at_one_day(self):
        self.assertEqual(timestamp_text(86400), "00:00")
        self.assertEqual(timestamp_text(90061), "01:01")

    # 0 未満は ValueError になることを確かめる。
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            timestamp_text(-1)

    # int 以外（bool・float・str を含む）は TypeError になることを確かめる。
    def test_non_int_raises_type_error(self):
        for value in (True, 1.0, "1", None):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    timestamp_text(value)


if __name__ == "__main__":
    unittest.main()
