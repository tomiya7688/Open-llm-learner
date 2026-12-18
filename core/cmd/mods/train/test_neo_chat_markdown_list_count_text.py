import unittest

from neo_chat_markdown_list_count_text import neo_chat_markdown_list_count_text


class TestNeoChatMarkdownListCountText(unittest.TestCase):
    # 正常系: 1 以上は「N 項目」
    def test_positive_counts(self):
        self.assertEqual(neo_chat_markdown_list_count_text(1), "1 項目")
        self.assertEqual(neo_chat_markdown_list_count_text(12), "12 項目")

    # 境界: 0 は「項目なし」
    def test_zero_is_none(self):
        self.assertEqual(neo_chat_markdown_list_count_text(0), "項目なし")

    # 境界: 負の値は ValueError
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_markdown_list_count_text(-1)

    # 型エラー: float・str・bool は TypeError
    def test_type_errors(self):
        for value in (1.0, "3", True, None):
            with self.assertRaises(TypeError):
                neo_chat_markdown_list_count_text(value)


if __name__ == "__main__":
    unittest.main()
