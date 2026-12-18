import unittest

from neo_chat_ttft_ms_text import neo_chat_ttft_ms_text


class TestNeoChatTtftMsText(unittest.TestCase):
    # 正常系: ミリ秒を秒にして小数第 1 位で表示する
    def test_basic_format(self):
        self.assertEqual(neo_chat_ttft_ms_text(1500), "1.5 秒")
        self.assertEqual(neo_chat_ttft_ms_text(120000), "120.0 秒")

    # 境界: 0 は「0.0 秒」
    def test_zero(self):
        self.assertEqual(neo_chat_ttft_ms_text(0), "0.0 秒")

    # 丸め: 小数第 2 位以下は四捨五入（半分は切り上げ）
    def test_rounding_half_up(self):
        self.assertEqual(neo_chat_ttft_ms_text(1250), "1.3 秒")
        self.assertEqual(neo_chat_ttft_ms_text(1249), "1.2 秒")
        self.assertEqual(neo_chat_ttft_ms_text(49), "0.0 秒")
        self.assertEqual(neo_chat_ttft_ms_text(50), "0.1 秒")

    # 負の値は ValueError
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_ttft_ms_text(-1)

    # 型違い: float・bool は TypeError
    def test_float_and_bool_raise_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_ttft_ms_text(1.5)
        with self.assertRaises(TypeError):
            neo_chat_ttft_ms_text(True)


if __name__ == "__main__":
    unittest.main()
