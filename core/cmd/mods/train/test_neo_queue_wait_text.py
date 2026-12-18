import unittest

from neo_queue_wait_text import queue_wait_text


class QueueWaitTextTest(unittest.TestCase):
    # 正常系: 秒と分の表示、分の切捨てを確認する

    def test_zero_seconds(self):
        self.assertEqual(queue_wait_text(0), "待ち 0秒")

    def test_one_second(self):
        self.assertEqual(queue_wait_text(1), "待ち 1秒")

    def test_fifty_nine_seconds_stays_in_seconds(self):
        self.assertEqual(queue_wait_text(59), "待ち 59秒")

    def test_sixty_seconds_becomes_one_minute(self):
        self.assertEqual(queue_wait_text(60), "待ち 1分")

    def test_119_seconds_truncates_to_one_minute(self):
        self.assertEqual(queue_wait_text(119), "待ち 1分")

    def test_120_seconds_becomes_two_minutes(self):
        self.assertEqual(queue_wait_text(120), "待ち 2分")

    def test_3599_seconds_truncates_to_59_minutes(self):
        self.assertEqual(queue_wait_text(3599), "待ち 59分")

    def test_3600_seconds_becomes_60_minutes(self):
        self.assertEqual(queue_wait_text(3600), "待ち 60分")

    # 異常系: 負の値は ValueError、型違い（bool を含む）は TypeError とする

    def test_rejects_minus_one(self):
        with self.assertRaises(ValueError):
            queue_wait_text(-1)

    def test_rejects_minus_sixty(self):
        with self.assertRaises(ValueError):
            queue_wait_text(-60)

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            queue_wait_text(1.5)

    def test_rejects_whole_float(self):
        with self.assertRaises(TypeError):
            queue_wait_text(60.0)

    def test_rejects_numeric_string(self):
        with self.assertRaises(TypeError):
            queue_wait_text("60")

    def test_rejects_true(self):
        with self.assertRaises(TypeError):
            queue_wait_text(True)

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            queue_wait_text(None)

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            queue_wait_text([60])


if __name__ == "__main__":
    unittest.main()
