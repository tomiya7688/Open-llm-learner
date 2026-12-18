import unittest

from neo_chat_trim_count_text import neo_chat_trim_count_text


class TestNeoChatTrimCountText(unittest.TestCase):
    # 正常系: 件数を文字列にする
    def test_some_removed(self):
        self.assertEqual(neo_chat_trim_count_text(3), "古い 3 件を省いた")

    def test_large_count(self):
        self.assertEqual(neo_chat_trim_count_text(1000), "古い 1000 件を省いた")

    # 境界: 0 件は「省いていない」、1 件は単数でも同じ形式
    def test_zero_is_not_trimmed(self):
        self.assertEqual(neo_chat_trim_count_text(0), "省いていない")

    def test_one_removed(self):
        self.assertEqual(neo_chat_trim_count_text(1), "古い 1 件を省いた")

    def test_negative_rejected(self):
        with self.assertRaises(ValueError):
            neo_chat_trim_count_text(-1)

    # 型エラー: float、bool、str は TypeError
    def test_float_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_trim_count_text(2.0)

    def test_bool_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_trim_count_text(True)

    def test_str_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_trim_count_text("3")


if __name__ == "__main__":
    unittest.main()
