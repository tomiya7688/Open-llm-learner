import unittest

from neo_model_card_title_text_u8833 import neo_model_card_title_text_u8833


class NeoModelCardTitleTextU8833Test(unittest.TestCase):
    # 正常系: 見出しの形にする

    def test_builds_markdown_heading(self):
        self.assertEqual(neo_model_card_title_text_u8833("neo-tiny"), "# neo-tiny")

    def test_accepts_exactly_80_chars(self):
        name = "a" * 80
        self.assertEqual(neo_model_card_title_text_u8833(name), "# " + name)

    # 拒否系: 空・長すぎ・型違いを確認する

    def test_rejects_empty_or_blank_name(self):
        with self.assertRaises(ValueError):
            neo_model_card_title_text_u8833("")
        with self.assertRaises(ValueError):
            neo_model_card_title_text_u8833("  ")

    def test_rejects_over_80_chars(self):
        with self.assertRaises(ValueError):
            neo_model_card_title_text_u8833("a" * 81)

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_model_card_title_text_u8833(None)
        with self.assertRaises(TypeError):
            neo_model_card_title_text_u8833(3)


if __name__ == "__main__":
    unittest.main()
