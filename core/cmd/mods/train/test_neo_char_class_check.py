import unittest

from neo_char_class_check import char_class_check


class CharClassCheckTest(unittest.TestCase):
    # 正常系: 単一の文字種や記号だけの文字列は問題なしとする

    def test_hiragana_only_is_ok(self):
        self.assertEqual(char_class_check("こんにちは"), {"ok": True, "problems": []})

    def test_katakana_only_is_ok(self):
        self.assertEqual(char_class_check("カタカナ"), {"ok": True, "problems": []})

    def test_kanji_only_is_ok(self):
        self.assertEqual(char_class_check("東京"), {"ok": True, "problems": []})

    def test_ascii_only_is_ok(self):
        self.assertEqual(char_class_check("abc123"), {"ok": True, "problems": []})

    def test_empty_string_is_ok(self):
        self.assertEqual(char_class_check(""), {"ok": True, "problems": []})

    def test_symbols_are_not_a_kind(self):
        self.assertEqual(char_class_check("記号!?"), {"ok": True, "problems": []})

    def test_space_is_not_a_kind(self):
        self.assertEqual(char_class_check("漢字 "), {"ok": True, "problems": []})

    def test_katakana_long_vowel_is_katakana(self):
        self.assertEqual(char_class_check("ー"), {"ok": True, "problems": []})

    # 異常系: 2種類以上の混在と型違いを確認する

    def test_hiragana_and_katakana_mixed(self):
        self.assertEqual(
            char_class_check("ひらがなカタカナ"),
            {"ok": False, "problems": ["文字種が混在"]},
        )

    def test_hiragana_and_kanji_mixed(self):
        self.assertEqual(char_class_check("こ漢"), {"ok": False, "problems": ["文字種が混在"]})

    def test_kanji_and_ascii_mixed(self):
        self.assertEqual(char_class_check("漢字abc"), {"ok": False, "problems": ["文字種が混在"]})

    def test_katakana_and_ascii_mixed(self):
        self.assertEqual(char_class_check("カ1"), {"ok": False, "problems": ["文字種が混在"]})

    def test_ascii_and_hiragana_mixed(self):
        self.assertEqual(char_class_check("Aあ"), {"ok": False, "problems": ["文字種が混在"]})

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            char_class_check(None)

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            char_class_check(123)

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            char_class_check(b"abc")

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            char_class_check(["a", "b"])

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            char_class_check(True)

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            char_class_check(1.5)

    def test_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            char_class_check({"a": 1})

    def test_tuple_raises_type_error(self):
        with self.assertRaises(TypeError):
            char_class_check(("か", "カ"))


if __name__ == "__main__":
    unittest.main()
