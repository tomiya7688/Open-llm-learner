import unittest

from neo_chat_context_used_text import neo_chat_context_used_text


class TestNeoChatContextUsedText(unittest.TestCase):
    # 正常系: 使用量の割合を「文脈 N%」にする
    def test_basic_percent(self):
        self.assertEqual(neo_chat_context_used_text(50, 100), "文脈 50%")
        self.assertEqual(neo_chat_context_used_text(1, 3), "文脈 33%")

    # 境界: 0 は 0%、使用量と上限が等しければ 100%
    def test_zero_and_full(self):
        self.assertEqual(neo_chat_context_used_text(0, 8), "文脈 0%")
        self.assertEqual(neo_chat_context_used_text(8, 8), "文脈 100%")

    # 丸め: 整数に四捨五入（半分は切り上げ）
    def test_rounding_half_up(self):
        self.assertEqual(neo_chat_context_used_text(1, 8), "文脈 13%")
        self.assertEqual(neo_chat_context_used_text(2, 3), "文脈 67%")

    # 範囲外: 使用量が上限を超えると ValueError
    def test_over_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_context_used_text(101, 100)

    # 範囲外: 使用量が負、上限が 0 は ValueError
    def test_invalid_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_context_used_text(-1, 10)
        with self.assertRaises(ValueError):
            neo_chat_context_used_text(0, 0)

    # 型違い: float と bool は TypeError
    def test_float_and_bool_raise_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_context_used_text(1.0, 10)
        with self.assertRaises(TypeError):
            neo_chat_context_used_text(1, True)


if __name__ == "__main__":
    unittest.main()
