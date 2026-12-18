import unittest

from neo_tokenizer_kind_label import tokenizer_kind_label


class TokenizerKindLabelTest(unittest.TestCase):
    # 正常系: 既知の種類が表示名に変わることを確認する

    def test_known_kinds_map_to_labels(self):
        self.assertEqual(tokenizer_kind_label("bpe"), "BPE")
        self.assertEqual(tokenizer_kind_label("wordpiece"), "WordPiece")
        self.assertEqual(tokenizer_kind_label("char"), "文字単位")

    # 拒否系: 未知の種類と型違いを確認する

    def test_rejects_unknown_kind(self):
        with self.assertRaises(ValueError):
            tokenizer_kind_label("unigram")
        with self.assertRaises(ValueError):
            tokenizer_kind_label("BPE")

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            tokenizer_kind_label(None)
        with self.assertRaises(TypeError):
            tokenizer_kind_label(True)


if __name__ == "__main__":
    unittest.main()
