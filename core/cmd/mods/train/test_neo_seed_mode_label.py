import unittest

from neo_seed_mode_label import neo_seed_mode_label


class NeoSeedModeLabelTest(unittest.TestCase):
    # 正常系: 2 つの種類の表示名を確認する

    def test_fixed_and_random_labels(self):
        self.assertEqual(neo_seed_mode_label("fixed"), "固定")
        self.assertEqual(neo_seed_mode_label("random"), "毎回変える")

    # 拒否系: 対応表に無い値と型違いを確認する

    def test_unknown_mode_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_seed_mode_label("FIXED")
        with self.assertRaises(ValueError):
            neo_seed_mode_label("")

    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_seed_mode_label(None)
        with self.assertRaises(TypeError):
            neo_seed_mode_label(1)


if __name__ == "__main__":
    unittest.main()
