import unittest

from neo_note_text_check import neo_note_text_check


class NeoNoteTextCheckTest(unittest.TestCase):
    # 正常系: 境界を含む有効な長さを確認する

    def test_empty_memo_is_ok(self):
        self.assertEqual(neo_note_text_check(""), {"ok": True, "problems": []})

    def test_short_memo_is_ok(self):
        self.assertEqual(neo_note_text_check("学習メモ"), {"ok": True, "problems": []})

    def test_exactly_2000_chars_is_ok(self):
        self.assertTrue(neo_note_text_check("a" * 2000)["ok"])

    def test_newline_counts_as_char(self):
        self.assertTrue(neo_note_text_check("a\nb")["ok"])

    def test_multibyte_counts_by_char(self):
        self.assertTrue(neo_note_text_check("あ" * 2000)["ok"])

    def test_japanese_text_ok(self):
        self.assertTrue(neo_note_text_check("損失が下がった")["ok"])

    def test_whitespace_only_is_ok(self):
        self.assertTrue(neo_note_text_check("   ")["ok"])

    def test_long_strings_are_ok_at_1999(self):
        self.assertTrue(neo_note_text_check("b" * 1999)["ok"])

    # 異常系: 超過と型違いを確認する

    def test_2001_chars_is_rejected(self):
        self.assertEqual(
            neo_note_text_check("a" * 2001),
            {"ok": False, "problems": ["メモが長すぎる"]},
        )

    def test_far_over_limit_is_rejected(self):
        self.assertFalse(neo_note_text_check("c" * 5000)["ok"])

    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_note_text_check(None)
        with self.assertRaises(TypeError):
            neo_note_text_check(10)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_note_text_check(True)

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_note_text_check(b"abc")

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_note_text_check(["a"])

    def test_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_note_text_check({})

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_note_text_check(1.5)

    def test_2001_multibyte_chars_is_rejected(self):
        self.assertFalse(neo_note_text_check("あ" * 2001)["ok"])


if __name__ == "__main__":
    unittest.main()
