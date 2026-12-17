import unittest

from neo_order_dir_text import neo_order_dir_text


class NeoOrderDirTextTest(unittest.TestCase):
    # 正常系: 2 種の向きの表示を確認する

    def test_asc_is_ascending_label(self):
        self.assertEqual(neo_order_dir_text("asc"), "昇順")

    def test_desc_is_descending_label(self):
        self.assertEqual(neo_order_dir_text("desc"), "降順")

    def test_returns_str(self):
        self.assertIsInstance(neo_order_dir_text("asc"), str)

    def test_labels_differ(self):
        self.assertNotEqual(neo_order_dir_text("asc"), neo_order_dir_text("desc"))

    # 異常系: 未知の値と型違いを確認する

    def test_unknown_direction_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_order_dir_text("up")

    def test_uppercase_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_order_dir_text("ASC")

    def test_empty_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_order_dir_text("")

    def test_whitespace_padded_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_order_dir_text(" asc")

    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_order_dir_text(None)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_order_dir_text(True)

    def test_asc_exact_str(self):
        self.assertEqual(neo_order_dir_text("asc"), "昇順")

    def test_desc_exact_str(self):
        self.assertEqual(neo_order_dir_text("desc"), "降順")

    def test_asc_label_not_empty(self):
        self.assertTrue(neo_order_dir_text("asc"))

    def test_desc_label_not_empty(self):
        self.assertTrue(neo_order_dir_text("desc"))

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_order_dir_text(1.0)

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_order_dir_text(["asc"])


if __name__ == "__main__":
    unittest.main()
