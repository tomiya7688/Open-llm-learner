import unittest

from neo_agent_backoff_ms_text import neo_agent_backoff_ms_text


class NeoAgentBackoffMsTextTest(unittest.TestCase):
    # ミリ秒を「N 秒」にし、小数第1位で四捨五入することを確かめる
    def test_formats_seconds_with_one_decimal(self):
        self.assertEqual(neo_agent_backoff_ms_text(1500), "1.5 秒")
        self.assertEqual(neo_agent_backoff_ms_text(2000), "2.0 秒")
        self.assertEqual(neo_agent_backoff_ms_text(0), "0.0 秒")

    def test_rounds_half_up_at_first_decimal(self):
        self.assertEqual(neo_agent_backoff_ms_text(1550), "1.6 秒")
        self.assertEqual(neo_agent_backoff_ms_text(1549), "1.5 秒")

    def test_rejects_negative_with_value_error(self):
        with self.assertRaises(ValueError):
            neo_agent_backoff_ms_text(-1)

    def test_rejects_wrong_type_with_type_error(self):
        for bad in ("1000", 1.5, None):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    neo_agent_backoff_ms_text(bad)

    def test_rejects_bool_as_int(self):
        with self.assertRaises(TypeError):
            neo_agent_backoff_ms_text(True)


if __name__ == "__main__":
    unittest.main()
