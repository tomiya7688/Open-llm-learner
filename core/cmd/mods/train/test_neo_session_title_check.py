import unittest

from neo_session_title_check import session_title_check


class SessionTitleCheckTest(unittest.TestCase):
    # 正常系: 範囲内の長さを確認する

    def test_one_char_is_ok(self):
        self.assertEqual(session_title_check("a"), {"ok": True, "problems": []})

    def test_eighty_chars_is_ok(self):
        self.assertEqual(session_title_check("a" * 80), {"ok": True, "problems": []})

    def test_typical_title_is_ok(self):
        self.assertTrue(session_title_check("学習の相談")["ok"])

    def test_japanese_counts_per_char(self):
        self.assertTrue(session_title_check("あ" * 80)["ok"])

    # 拒否系: 空・超過・型違いを確認する

    def test_empty_is_rejected(self):
        result = session_title_check("")
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["題名の長さが範囲外"])

    def test_eighty_one_chars_is_rejected(self):
        result = session_title_check("a" * 81)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["題名の長さが範囲外"])

    def test_long_title_is_rejected(self):
        self.assertFalse(session_title_check("b" * 500)["ok"])

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            session_title_check(None)

    def test_rejects_bytes_and_int(self):
        with self.assertRaises(TypeError):
            session_title_check(b"abc")
        with self.assertRaises(TypeError):
            session_title_check(10)


    def test_two_chars_is_ok(self):
        self.assertTrue(session_title_check("ab")["ok"])

    def test_title_with_spaces_is_ok(self):
        self.assertTrue(session_title_check("  a  ")["ok"])

    def test_seventy_nine_chars_is_ok(self):
        self.assertTrue(session_title_check("c" * 79)["ok"])

    def test_mixed_script_at_limit_is_ok(self):
        self.assertTrue(session_title_check("学習A1" * 16)["ok"])

    def test_title_with_newline_length_counted(self):
        self.assertTrue(session_title_check("a" * 79 + "\n")["ok"])

    def test_eighty_one_japanese_chars_is_rejected(self):
        self.assertFalse(session_title_check("あ" * 81)["ok"])

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            session_title_check(1.0)

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            session_title_check(["題名"])

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            session_title_check(True)


if __name__ == "__main__":
    unittest.main()
