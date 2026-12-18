import unittest

from neo_chat_edit_check import neo_chat_edit_check


class TestNeoChatEditCheck(unittest.TestCase):
    def test_normal_change_is_ok(self):
        self.assertEqual(neo_chat_edit_check("こんにちは", "こんばんは"), {"ok": True, "problems": []})

    def test_empty_edit_reports_empty(self):
        self.assertEqual(neo_chat_edit_check("元", ""), {"ok": False, "problems": ["空の発言"]})

    def test_whitespace_only_counts_as_empty(self):
        self.assertEqual(neo_chat_edit_check("元", "  \n")["problems"], ["空の発言"])

    def test_same_text_reports_no_change(self):
        self.assertEqual(neo_chat_edit_check("同じ", "同じ"), {"ok": False, "problems": ["変更がない"]})

    def test_empty_and_same_reports_both(self):
        self.assertEqual(neo_chat_edit_check("", ""), {"ok": False, "problems": ["空の発言", "変更がない"]})

    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_edit_check(None, "a")
        with self.assertRaises(TypeError):
            neo_chat_edit_check("a", 1)


if __name__ == "__main__":
    unittest.main()
