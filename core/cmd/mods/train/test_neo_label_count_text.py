import unittest

from neo_label_count_text import neo_label_count_text


class NeoLabelCountTextTest(unittest.TestCase):
    # 正常系: 最多と最少の表示を確認する

    def test_shows_max_and_min(self):
        self.assertEqual(neo_label_count_text([12, 3, 7]), "最多 12 件 / 最少 3 件")

    def test_same_value_when_single_class(self):
        self.assertEqual(neo_label_count_text([4]), "最多 4 件 / 最少 4 件")

    def test_accepts_zero(self):
        self.assertEqual(neo_label_count_text([0, 5]), "最多 5 件 / 最少 0 件")

    # 拒否系: 空・負の件数と型違いを確認する

    def test_rejects_empty_list(self):
        with self.assertRaises(ValueError):
            neo_label_count_text([])

    def test_rejects_negative_count(self):
        with self.assertRaises(ValueError):
            neo_label_count_text([3, -1])

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_label_count_text([True, 2])
        with self.assertRaises(TypeError):
            neo_label_count_text([1.5, 2])
        with self.assertRaises(TypeError):
            neo_label_count_text(3)


if __name__ == "__main__":
    unittest.main()
