import unittest

from neo_priority_label_text import PRIORITY_LABELS, priority_label_text


class PriorityLabelTextTest(unittest.TestCase):
    # 正常系: 三つの優先度が日本語の表示名になることを確認する

    def test_high_is_priority(self):
        self.assertEqual(priority_label_text("high"), "優先")

    def test_normal_is_normal(self):
        self.assertEqual(priority_label_text("normal"), "通常")

    def test_low_is_low(self):
        self.assertEqual(priority_label_text("low"), "低")

    def test_mapping_table_is_complete(self):
        self.assertEqual(PRIORITY_LABELS, {"high": "優先", "normal": "通常", "low": "低"})

    def test_result_is_str(self):
        self.assertIsInstance(priority_label_text("high"), str)

    def test_repeated_call_is_same(self):
        self.assertEqual(priority_label_text("low"), priority_label_text("low"))

    def test_all_labels_are_distinct(self):
        labels = {priority_label_text(k) for k in ("high", "normal", "low")}
        self.assertEqual(len(labels), 3)

    def test_normal_label_not_empty(self):
        self.assertTrue(priority_label_text("normal"))

    # 異常系: 対応表に無い文字列は ValueError、型違いは TypeError とする

    def test_uppercase_is_rejected(self):
        with self.assertRaises(ValueError):
            priority_label_text("High")

    def test_empty_string_is_rejected(self):
        with self.assertRaises(ValueError):
            priority_label_text("")

    def test_surrounding_space_is_rejected(self):
        with self.assertRaises(ValueError):
            priority_label_text(" high")

    def test_unknown_word_is_rejected(self):
        with self.assertRaises(ValueError):
            priority_label_text("urgent")

    def test_japanese_word_is_rejected(self):
        with self.assertRaises(ValueError):
            priority_label_text("優先")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            priority_label_text(None)

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            priority_label_text(1)

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            priority_label_text(b"high")


if __name__ == "__main__":
    unittest.main()
