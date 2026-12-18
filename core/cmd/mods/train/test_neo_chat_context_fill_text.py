import unittest

from neo_chat_context_fill_text import neo_chat_context_fill_text


class TestNeoChatContextFillText(unittest.TestCase):
    # 正常系: 使用割合を整数で表示する
    def test_half(self):
        self.assertEqual(neo_chat_context_fill_text(50, 100), "50% 使用")

    def test_truncates_fraction(self):
        self.assertEqual(neo_chat_context_fill_text(1, 3), "33% 使用")

    def test_zero_used(self):
        self.assertEqual(neo_chat_context_fill_text(0, 10), "0% 使用")

    # 境界: 上限ちょうどは 100%、上限 1 も扱える
    def test_full_is_hundred(self):
        self.assertEqual(neo_chat_context_fill_text(10, 10), "100% 使用")

    def test_limit_one(self):
        self.assertEqual(neo_chat_context_fill_text(1, 1), "100% 使用")

    def test_limit_zero_rejected(self):
        with self.assertRaises(ValueError):
            neo_chat_context_fill_text(0, 0)

    def test_negative_used_rejected(self):
        with self.assertRaises(ValueError):
            neo_chat_context_fill_text(-1, 10)

    def test_over_limit_rejected(self):
        with self.assertRaises(ValueError):
            neo_chat_context_fill_text(11, 10)

    # 型エラー: float や bool は TypeError
    def test_float_used_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_context_fill_text(5.0, 10)

    def test_bool_used_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_context_fill_text(True, 10)

    def test_str_limit_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_context_fill_text(5, "10")

    def test_bool_limit_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_context_fill_text(1, False)


if __name__ == "__main__":
    unittest.main()
