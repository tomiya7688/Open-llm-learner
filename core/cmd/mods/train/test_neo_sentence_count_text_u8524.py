import unittest

from neo_sentence_count_text_u8524 import sentence_count_text_u8524


class SentenceCountTextU8524Test(unittest.TestCase):
    # 正常系: 文末記号の数を「N 文」の形にする

    def test_counts_japanese_period(self):
        self.assertEqual(sentence_count_text_u8524("今日は晴れ。明日は雨。"), "2 文")

    def test_counts_ascii_period(self):
        self.assertEqual(sentence_count_text_u8524("One. Two."), "2 文")

    def test_counts_exclamation_and_question(self):
        self.assertEqual(sentence_count_text_u8524("本当!? はい！？"), "4 文")

    def test_counts_ascii_exclamation_and_question(self):
        self.assertEqual(sentence_count_text_u8524("Hi! Really?"), "2 文")

    def test_empty_string_is_zero(self):
        self.assertEqual(sentence_count_text_u8524(""), "0 文")

    def test_no_terminator_is_zero(self):
        self.assertEqual(sentence_count_text_u8524("終端なし"), "0 文")

    def test_consecutive_terminators_each_count(self):
        self.assertEqual(sentence_count_text_u8524("えー。。。"), "3 文")

    def test_comma_is_not_counted(self):
        self.assertEqual(sentence_count_text_u8524("a、b,c"), "0 文")

    # 異常系: 型違いは TypeError

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            sentence_count_text_u8524(None)

    def test_rejects_int(self):
        with self.assertRaises(TypeError):
            sentence_count_text_u8524(1)

    def test_rejects_bytes(self):
        with self.assertRaises(TypeError):
            sentence_count_text_u8524(b"a.")

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            sentence_count_text_u8524(["。"])

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            sentence_count_text_u8524(True)

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            sentence_count_text_u8524(0.5)

    def test_rejects_dict(self):
        with self.assertRaises(TypeError):
            sentence_count_text_u8524({"。": 1})

    def test_rejects_tuple(self):
        with self.assertRaises(TypeError):
            sentence_count_text_u8524(("。",))


if __name__ == "__main__":
    unittest.main()
