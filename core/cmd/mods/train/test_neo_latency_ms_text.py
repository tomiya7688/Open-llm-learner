import unittest

from neo_latency_ms_text import neo_latency_ms_text


class NeoLatencyMsTextTest(unittest.TestCase):
    # 正常系: ミリ秒から秒への変換と小数 1 桁を確認する

    def test_converts_ms_to_seconds_one_decimal(self):
        self.assertEqual(neo_latency_ms_text(1500), "1.5 秒")
        self.assertEqual(neo_latency_ms_text(2000), "2.0 秒")

    # 範囲境界: 0 と四捨五入の境界を確認する

    def test_zero_boundary(self):
        self.assertEqual(neo_latency_ms_text(0), "0.0 秒")

    def test_rounds_half_up_at_tenth_boundary(self):
        self.assertEqual(neo_latency_ms_text(1049), "1.0 秒")
        self.assertEqual(neo_latency_ms_text(1050), "1.1 秒")
        self.assertEqual(neo_latency_ms_text(999), "1.0 秒")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_latency_ms_text(-1)

    def test_rejects_bool_and_float(self):
        with self.assertRaises(TypeError):
            neo_latency_ms_text(True)
        with self.assertRaises(TypeError):
            neo_latency_ms_text(1.5)


if __name__ == "__main__":
    unittest.main()
