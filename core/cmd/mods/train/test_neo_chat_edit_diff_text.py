import unittest

from neo_chat_edit_diff_text import neo_chat_edit_diff_text


class TestNeoChatEditDiffText(unittest.TestCase):
    def test_increase(self):
        self.assertEqual(neo_chat_edit_diff_text(3, 8), "+5 字")

    def test_decrease(self):
        self.assertEqual(neo_chat_edit_diff_text(8, 3), "-5 字")

    def test_no_change(self):
        self.assertEqual(neo_chat_edit_diff_text(4, 4), "変更なし")

    def test_zero_boundary(self):
        self.assertEqual(neo_chat_edit_diff_text(0, 0), "変更なし")
        self.assertEqual(neo_chat_edit_diff_text(0, 1), "+1 字")
        self.assertEqual(neo_chat_edit_diff_text(1, 0), "-1 字")

    def test_negative_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_edit_diff_text(-1, 0)
        with self.assertRaises(ValueError):
            neo_chat_edit_diff_text(0, -1)

    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_edit_diff_text("1", 2)
        with self.assertRaises(TypeError):
            neo_chat_edit_diff_text(1, 2.0)
        with self.assertRaises(TypeError):
            neo_chat_edit_diff_text(True, 2)
        with self.assertRaises(TypeError):
            neo_chat_edit_diff_text(1, False)


if __name__ == "__main__":
    unittest.main()
