import unittest

from neo_script_mix_text import script_mix_text


class ScriptMixTextTest(unittest.TestCase):
    # 正常系: 文字種ごとと組み合わせの判定を確認する

    def test_hiragana_only(self):
        self.assertEqual(script_mix_text("こんにちは"), "ひらがな")

    def test_katakana_only(self):
        self.assertEqual(script_mix_text("カタカナ"), "カタカナ")

    def test_kanji_only(self):
        self.assertEqual(script_mix_text("漢字"), "漢字")

    def test_alnum_only(self):
        self.assertEqual(script_mix_text("abc123"), "英数")

    def test_all_four_in_fixed_order(self):
        self.assertEqual(script_mix_text("a1漢字カナこ"), "ひらがな、カタカナ、漢字、英数")

    def test_katakana_and_kanji(self):
        self.assertEqual(script_mix_text("日本語テキスト"), "カタカナ、漢字")

    def test_hiragana_and_alnum_order(self):
        self.assertEqual(script_mix_text("x1のあ"), "ひらがな、英数")

    def test_prolonged_sound_mark_is_katakana(self):
        self.assertEqual(script_mix_text("ー"), "カタカナ")

    def test_empty_string_returns_none_label(self):
        self.assertEqual(script_mix_text(""), "なし")

    def test_symbols_only_returns_none_label(self):
        self.assertEqual(script_mix_text("!?。、 "), "なし")


class ScriptMixTextErrorTest(unittest.TestCase):
    # 異常系: 型違いは TypeError になることを確認する

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            script_mix_text(None)

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            script_mix_text(123)

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            script_mix_text(b"abc")

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            script_mix_text(["あ"])

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            script_mix_text(True)

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            script_mix_text(1.5)

    def test_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            script_mix_text({"text": "あ"})

    def test_bytearray_raises_type_error(self):
        with self.assertRaises(TypeError):
            script_mix_text(bytearray(b"a"))


if __name__ == "__main__":
    unittest.main()
