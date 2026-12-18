# 判断: 純粋関数。副作用なし。
import unittest

from neo_style_tone_label import neo_style_tone_label


class NeoStyleToneLabelTest(unittest.TestCase):
    # 正常系: polite は「です・ます調」、plain は「だ・である調」
    def test_labels(self):
        self.assertEqual(neo_style_tone_label("polite"), "です・ます調")
        self.assertEqual(neo_style_tone_label("plain"), "だ・である調")

    # 値エラー: 仕様外の文字列、空文字、大文字違いは ValueError
    def test_unknown_style_is_value_error(self):
        for style in ["", "casual", "Polite"]:
            with self.assertRaises(ValueError):
                neo_style_tone_label(style)

    # 型エラー: None、int、bool は TypeError
    def test_type_error(self):
        for style in [None, 1, True]:
            with self.assertRaises(TypeError):
                neo_style_tone_label(style)


if __name__ == "__main__":
    unittest.main()
