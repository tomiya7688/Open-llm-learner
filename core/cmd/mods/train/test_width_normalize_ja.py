"""width_normalize_ja.normalize_width_ja の単体試験。"""

import unittest

from width_normalize_ja import normalize_width_ja


class NormalizeWidthJaTest(unittest.TestCase):
    # 全角英字・数字が半角になること。
    def test_fullwidth_alphanumerics_become_halfwidth(self):
        self.assertEqual(normalize_width_ja("ＡＢＣｘｙｚ０１２９"), "ABCxyz0129")

    # 全角記号が対応する半角になること。
    def test_fullwidth_symbols_become_halfwidth(self):
        self.assertEqual(normalize_width_ja("！？（）＃＄％＆"), "!?()#$%&")

    # 全角空白が半角空白になること。
    def test_fullwidth_space_becomes_halfwidth_space(self):
        self.assertEqual(normalize_width_ja("あ\u3000い"), "あ い")

    # 全角カタカナは変わらないこと。
    def test_fullwidth_katakana_is_unchanged(self):
        text = "カタカナ・ヴァイオリン"
        self.assertEqual(normalize_width_ja(text), text)

    # 半角カタカナは変わらないこと（NFKC のように全角へ写さない）。
    def test_halfwidth_katakana_is_unchanged(self):
        text = "ｶﾀｶﾅ"
        self.assertEqual(normalize_width_ja(text), text)

    # 空文字列は空文字列のまま返ること。
    def test_empty_string_returns_empty_string(self):
        self.assertEqual(normalize_width_ja(""), "")

    # 既に半角のみの文字列は変わらないこと。
    def test_halfwidth_ascii_is_unchanged(self):
        text = "abc 123 !?"
        self.assertEqual(normalize_width_ja(text), text)

    # ひらがな・漢字は変わらないこと。
    def test_hiragana_and_kanji_are_unchanged(self):
        text = "今日は良い天気です。"
        self.assertEqual(normalize_width_ja(text), text)

    # 全角と半角が混在する文でも、全角部分だけ変わること。
    def test_mixed_text_converts_only_fullwidth_parts(self):
        self.assertEqual(normalize_width_ja("ＡＩ　ｖｓ　ｶﾀｶﾅ"), "AI vs ｶﾀｶﾅ")

    # 文字列以外を渡すと TypeError になること（None）。
    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            normalize_width_ja(None)

    # 文字列以外を渡すと TypeError になること（整数）。
    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            normalize_width_ja(123)

    # 文字列以外を渡すと TypeError になること（bytes）。
    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            normalize_width_ja(b"ABC")


if __name__ == "__main__":
    unittest.main()
