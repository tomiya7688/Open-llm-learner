import unittest

from neo_theme_label_text_u8845 import neo_theme_label_text_u8845


class NeoThemeLabelTextU8845Test(unittest.TestCase):
    # 正常系: 三語の表示語を確認する

    def test_known_themes_map_to_labels(self):
        self.assertEqual(neo_theme_label_text_u8845("light"), "明るい")
        self.assertEqual(neo_theme_label_text_u8845("dark"), "暗い")
        self.assertEqual(neo_theme_label_text_u8845("system"), "システムに合わせる")

    # 拒否系: 三語以外と型違いを確認する

    def test_unknown_string_raises_value_error(self):
        for theme in ("", "Light", "auto", "dark "):
            with self.subTest(theme=theme):
                with self.assertRaises(ValueError):
                    neo_theme_label_text_u8845(theme)

    def test_rejects_non_str(self):
        for value in (None, 1, True):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    neo_theme_label_text_u8845(value)


if __name__ == "__main__":
    unittest.main()
