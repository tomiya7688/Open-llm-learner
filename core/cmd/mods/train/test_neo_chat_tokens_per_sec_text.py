import unittest

from neo_chat_tokens_per_sec_text import neo_chat_tokens_per_sec_text


class TestNeoChatTokensPerSecText(unittest.TestCase):
    # 正常系: 小数1桁に丸めて「tok/s」を付ける
    def test_format_one_decimal(self):
        self.assertEqual(neo_chat_tokens_per_sec_text(23.456), "23.5 tok/s")
        self.assertEqual(neo_chat_tokens_per_sec_text(7.0), "7.0 tok/s")

    # 境界: 0 と int の値も受け付ける
    def test_zero_and_int(self):
        self.assertEqual(neo_chat_tokens_per_sec_text(0.0), "0.0 tok/s")
        self.assertEqual(neo_chat_tokens_per_sec_text(5), "5.0 tok/s")

    # 境界: 負・NaN・無限大は ValueError
    def test_invalid_values_raise_value_error(self):
        for value in (-0.1, float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                neo_chat_tokens_per_sec_text(value)

    # 型エラー: str・None・bool は TypeError
    def test_type_errors(self):
        for value in ("10", None, True):
            with self.assertRaises(TypeError):
                neo_chat_tokens_per_sec_text(value)


if __name__ == "__main__":
    unittest.main()
