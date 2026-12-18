import unittest

from neo_chat_stream_speed_mode_label import neo_chat_stream_speed_mode_label


class NeoChatStreamSpeedModeLabelTest(unittest.TestCase):
    # 正常系: 3 種の識別子がそれぞれの表示名になる

    def test_instant(self):
        self.assertEqual(neo_chat_stream_speed_mode_label("instant"), "即時")

    def test_smooth(self):
        self.assertEqual(neo_chat_stream_speed_mode_label("smooth"), "なめらか")

    def test_slow(self):
        self.assertEqual(neo_chat_stream_speed_mode_label("slow"), "ゆっくり")

    # 境界値: 大文字・空・前後の空白は未知の識別子として ValueError

    def test_uppercase_raises(self):
        with self.assertRaises(ValueError):
            neo_chat_stream_speed_mode_label("Instant")

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            neo_chat_stream_speed_mode_label("")

    def test_surrounding_space_raises(self):
        with self.assertRaises(ValueError):
            neo_chat_stream_speed_mode_label(" slow ")

    def test_unknown_word_raises(self):
        with self.assertRaises(ValueError):
            neo_chat_stream_speed_mode_label("fast")

    # 型エラー: None・int・bytes は TypeError

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_stream_speed_mode_label(None)

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_stream_speed_mode_label(1)

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_stream_speed_mode_label(b"slow")


if __name__ == "__main__":
    unittest.main()
