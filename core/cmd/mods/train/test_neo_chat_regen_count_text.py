import unittest

from neo_chat_regen_count_text import neo_chat_regen_count_text


class TestNeoChatRegenCountText(unittest.TestCase):
    # 正常系: 0 は「再生成なし」、1 以上は回数を入れた文になる
    def test_known_counts(self):
        self.assertEqual(neo_chat_regen_count_text(0), "再生成なし")
        self.assertEqual(neo_chat_regen_count_text(1), "再生成 1 回")
        self.assertEqual(neo_chat_regen_count_text(12), "再生成 12 回")

    # 境界: 負の回数は ValueError
    def test_negative_count_raises_value_error(self):
        for value in (-1, -10):
            with self.assertRaises(ValueError):
                neo_chat_regen_count_text(value)

    # 型エラー: bool・float・str は TypeError（bool は int として扱わない）
    def test_type_errors(self):
        for value in (True, False, 1.0, "1"):
            with self.assertRaises(TypeError):
                neo_chat_regen_count_text(value)


if __name__ == "__main__":
    unittest.main()
