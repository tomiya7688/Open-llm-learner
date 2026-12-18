import unittest

from neo_chat_copy_label import neo_chat_copy_label


class TestNeoChatCopyLabel(unittest.TestCase):
    def test_labels(self):
        self.assertEqual(neo_chat_copy_label("message"), "発言")
        self.assertEqual(neo_chat_copy_label("code"), "コード")
        self.assertEqual(neo_chat_copy_label("table"), "表")

    def test_unknown_target_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_copy_label("image")
        with self.assertRaises(ValueError):
            neo_chat_copy_label("")
        with self.assertRaises(ValueError):
            neo_chat_copy_label("Message")

    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_copy_label(None)
        with self.assertRaises(TypeError):
            neo_chat_copy_label(1)


if __name__ == "__main__":
    unittest.main()
