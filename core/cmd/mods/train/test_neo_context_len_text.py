import unittest

from neo_context_len_text import neo_context_len_text


class NeoContextLenTextTest(unittest.TestCase):
    # 正常系: 3 桁区切りと「トークン」の付与を確認する

    def test_minimum_length(self):
        self.assertEqual(neo_context_len_text(1), "1 トークン")

    def test_small_length_without_separator(self):
        self.assertEqual(neo_context_len_text(512), "512 トークン")

    def test_example_from_spec(self):
        self.assertEqual(neo_context_len_text(2048), "2,048 トークン")

    def test_thousand_gets_separator(self):
        self.assertEqual(neo_context_len_text(1000), "1,000 トークン")

    def test_exact_four_thousand(self):
        self.assertEqual(neo_context_len_text(4096), "4,096 トークン")

    def test_hundred_thousand(self):
        self.assertEqual(neo_context_len_text(100000), "100,000 トークン")

    def test_million_gets_two_separators(self):
        self.assertEqual(neo_context_len_text(1000000), "1,000,000 トークン")

    def test_large_length(self):
        self.assertEqual(neo_context_len_text(131072), "131,072 トークン")

    # 異常系: 0 以下と型違いを確認する

    def test_rejects_zero(self):
        with self.assertRaises(ValueError):
            neo_context_len_text(0)

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_context_len_text(-1)

    def test_rejects_large_negative(self):
        with self.assertRaises(ValueError):
            neo_context_len_text(-2048)

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            neo_context_len_text(2048.0)

    def test_rejects_bool_true(self):
        with self.assertRaises(TypeError):
            neo_context_len_text(True)

    def test_rejects_bool_false(self):
        with self.assertRaises(TypeError):
            neo_context_len_text(False)

    def test_rejects_string(self):
        with self.assertRaises(TypeError):
            neo_context_len_text("2048")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_context_len_text(None)


if __name__ == "__main__":
    unittest.main()
