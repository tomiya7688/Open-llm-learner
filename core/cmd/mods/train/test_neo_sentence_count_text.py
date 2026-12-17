import unittest

from neo_sentence_count_text import count_sentences


class CountSentencesTest(unittest.TestCase):
    # 正常系: 句点類で区切って数えることを確認する

    def test_counts_sentences_ending_with_marks(self):
        self.assertEqual(count_sentences("猫だ。犬だ。鳥だ。"), {"count": 3, "text": "3 文"})

    def test_counts_all_end_marks(self):
        self.assertEqual(count_sentences("A!B?C。D!?")["count"], 4)

    def test_counts_trailing_fragment_without_mark(self):
        self.assertEqual(count_sentences("猫だ。犬だ"), {"count": 2, "text": "2 文"})

    # 境界値: 空や記号だけの入力を確認する

    def test_empty_string_is_zero(self):
        self.assertEqual(count_sentences(""), {"count": 0, "text": "0 文"})

    def test_only_marks_or_spaces_is_zero(self):
        self.assertEqual(count_sentences("。！ ？")["count"], 0)
        self.assertEqual(count_sentences("   ")["count"], 0)

    def test_consecutive_marks_count_once(self):
        # 「！？。」は連続する記号なので、区切りは 1 回だけ数える
        self.assertEqual(count_sentences("えっ！？。")["count"], 1)

    def test_single_sentence_without_mark(self):
        self.assertEqual(count_sentences("猫"), {"count": 1, "text": "1 文"})

    # 拒否系: 型違いを確認する

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            count_sentences(None)
        with self.assertRaises(TypeError):
            count_sentences(["猫だ。"])


if __name__ == "__main__":
    unittest.main()
