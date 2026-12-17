import unittest

from neo_dataset_source_label import neo_dataset_source_label


class NeoDatasetSourceLabelTest(unittest.TestCase):
    # 正常系: 各出どころの表示名と戻り値の性質を確認する

    def test_local_label(self):
        self.assertEqual(neo_dataset_source_label("local"), "この端末")

    def test_upload_label(self):
        self.assertEqual(neo_dataset_source_label("upload"), "アップロード")

    def test_hub_label(self):
        self.assertEqual(neo_dataset_source_label("hub"), "ハブから取得")

    def test_returns_str(self):
        self.assertIsInstance(neo_dataset_source_label("hub"), str)

    def test_three_labels_are_distinct(self):
        labels = {neo_dataset_source_label(s) for s in ("local", "upload", "hub")}
        self.assertEqual(len(labels), 3)

    def test_same_input_gives_same_output(self):
        self.assertEqual(neo_dataset_source_label("upload"), neo_dataset_source_label("upload"))

    def test_labels_are_not_empty(self):
        for source in ("local", "upload", "hub"):
            self.assertTrue(neo_dataset_source_label(source))

    def test_keyword_argument_works(self):
        self.assertEqual(neo_dataset_source_label(source="local"), "この端末")

    # 拒否系: 未知の値と型違いを確認する

    def test_empty_string_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_dataset_source_label("")

    def test_uppercase_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_dataset_source_label("LOCAL")

    def test_unknown_word_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_dataset_source_label("cloud")

    def test_surrounding_space_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_dataset_source_label(" hub")

    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_dataset_source_label(None)

    def test_int_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_dataset_source_label(1)

    def test_bool_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_dataset_source_label(True)

    def test_bytes_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_dataset_source_label(b"local")


if __name__ == "__main__":
    unittest.main()
