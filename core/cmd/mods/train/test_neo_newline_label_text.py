import unittest

from neo_newline_label_text import neo_newline_label_text


class NeoNewlineLabelTextTest(unittest.TestCase):
    # 正常系: 2 種の改行方式のラベルを確認する

    def test_known_newlines(self):
        self.assertEqual(neo_newline_label_text("lf"), "LF")
        self.assertEqual(neo_newline_label_text("crlf"), "CRLF")

    def test_case_insensitive(self):
        self.assertEqual(neo_newline_label_text("CRLF"), "CRLF")

    # 拒否系: 対応外と型違いを確認する

    def test_rejects_unknown_newline(self):
        with self.assertRaises(ValueError):
            neo_newline_label_text("cr")

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_newline_label_text(1)


if __name__ == "__main__":
    unittest.main()
