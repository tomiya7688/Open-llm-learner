import unittest

from neo_retry_delay_text_u8452 import neo_retry_delay_text_u8452


class NeoRetryDelayTextTest(unittest.TestCase):
    # 正常系: 2 の冪と上限 60 秒の表示を確認する

    def test_attempt_zero_waits_one_second(self):
        self.assertEqual(neo_retry_delay_text_u8452(0), "1 秒後に再試行")

    def test_attempt_one_waits_two_seconds(self):
        self.assertEqual(neo_retry_delay_text_u8452(1), "2 秒後に再試行")

    def test_attempt_two_waits_four_seconds(self):
        self.assertEqual(neo_retry_delay_text_u8452(2), "4 秒後に再試行")

    def test_attempt_three_waits_eight_seconds(self):
        self.assertEqual(neo_retry_delay_text_u8452(3), "8 秒後に再試行")

    def test_attempt_five_waits_thirty_two_seconds(self):
        self.assertEqual(neo_retry_delay_text_u8452(5), "32 秒後に再試行")

    def test_attempt_six_is_capped_at_sixty(self):
        self.assertEqual(neo_retry_delay_text_u8452(6), "60 秒後に再試行")

    def test_attempt_ten_is_capped_at_sixty(self):
        self.assertEqual(neo_retry_delay_text_u8452(10), "60 秒後に再試行")

    def test_very_large_attempt_is_capped_at_sixty(self):
        self.assertEqual(neo_retry_delay_text_u8452(1000), "60 秒後に再試行")

    # 異常系: 負の値と型違い（bool を含む）を確認する

    def test_rejects_negative_one(self):
        with self.assertRaises(ValueError):
            neo_retry_delay_text_u8452(-1)

    def test_rejects_very_negative(self):
        with self.assertRaises(ValueError):
            neo_retry_delay_text_u8452(-100)

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            neo_retry_delay_text_u8452(1.0)

    def test_rejects_bool_true(self):
        with self.assertRaises(TypeError):
            neo_retry_delay_text_u8452(True)

    def test_rejects_bool_false(self):
        with self.assertRaises(TypeError):
            neo_retry_delay_text_u8452(False)

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_retry_delay_text_u8452(None)

    def test_rejects_str(self):
        with self.assertRaises(TypeError):
            neo_retry_delay_text_u8452("2")

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            neo_retry_delay_text_u8452([1])


if __name__ == "__main__":
    unittest.main()
