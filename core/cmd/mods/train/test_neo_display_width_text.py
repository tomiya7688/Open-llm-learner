import unittest

from neo_display_width_text import display_width


class DisplayWidthTest(unittest.TestCase):
    # 正常系: 半角と全角の基本的な幅を確認する

    def test_ascii_is_one_per_char(self):
        self.assertEqual(display_width("abc"), 3)

    def test_wide_characters_are_two_each(self):
        # ひらがなは W、全角英字は F なので、どちらも 2 幅
        self.assertEqual(display_width("あ"), 2)
        self.assertEqual(display_width("Ａ"), 2)
        self.assertEqual(display_width("漢字"), 4)

    def test_mixed_text_adds_up(self):
        self.assertEqual(display_width("a漢b"), 4)

    # 境界値: 空文字、半角カナ、曖昧幅、結合文字の扱いを確認する

    def test_empty_string_is_zero(self):
        self.assertEqual(display_width(""), 0)

    def test_halfwidth_katakana_is_one(self):
        # 半角カナは H なので 1 幅
        self.assertEqual(display_width("ｱ"), 1)

    def test_ambiguous_width_counts_as_two(self):
        # ギリシャ文字は曖昧幅（A）なので、仕様どおり 2 幅
        self.assertEqual(display_width("α"), 2)

    def test_combining_mark_counts_per_code_point(self):
        # 結合文字は組み合わせず、1 コードポイントずつ数える（e は 1、U+0301 は A で 2）
        self.assertEqual(display_width("e\u0301"), 3)

    def test_control_character_is_one(self):
        self.assertEqual(display_width("\t"), 1)

    # 型エラー: str 以外は TypeError にする

    def test_rejects_non_string(self):
        for bad in [None, 5, b"abc", ["a"]]:
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    display_width(bad)


if __name__ == "__main__":
    unittest.main()
