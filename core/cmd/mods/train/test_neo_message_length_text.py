import unittest

from neo_message_length_text import neo_message_length_text


class NeoMessageLengthTextTest(unittest.TestCase):
    # 正常系: 通常の文字数と長文の境界を確認する

    def test_shows_count(self):
        self.assertEqual(neo_message_length_text(0), "0 文字")
        self.assertEqual(neo_message_length_text(999), "999 文字")

    def test_marks_long_text_from_1000(self):
        self.assertEqual(neo_message_length_text(1000), "1000 文字（長文）")

    # 拒否系: 負の値と型違いを確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_message_length_text(-1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_message_length_text(True)
        with self.assertRaises(TypeError):
            neo_message_length_text(1.0)


if __name__ == "__main__":
    unittest.main()
