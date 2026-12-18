import unittest

from neo_model_card_limit_text import neo_model_card_limit_text


class ModelCardLimitTextTest(unittest.TestCase):
    # 正常系: 「制限: 文」の形になることを確かめる

    def test_formats_limit_sentence(self):
        self.assertEqual(
            neo_model_card_limit_text("日本語の文章に偏る"),
            "制限: 日本語の文章に偏る",
        )

    # 範囲境界: 1 文字の文は受け付ける

    def test_single_character_is_accepted(self):
        self.assertEqual(neo_model_card_limit_text("短"), "制限: 短")

    # 拒否系: 空文字と型違いを確かめる

    def test_rejects_empty_text(self):
        with self.assertRaises(ValueError):
            neo_model_card_limit_text("")

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_model_card_limit_text(None)
        with self.assertRaises(TypeError):
            neo_model_card_limit_text(3)


if __name__ == "__main__":
    unittest.main()
