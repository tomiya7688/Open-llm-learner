import unittest

from neo_seed_label_text import neo_seed_label_text


class NeoSeedLabelTextTest(unittest.TestCase):
    # 正常系: 種の表示を確認する

    def test_zero_seed(self):
        self.assertEqual(neo_seed_label_text(0), "種 0")

    def test_positive_seed(self):
        self.assertEqual(neo_seed_label_text(42), "種 42")

    def test_negative_seed_kept_as_is(self):
        self.assertEqual(neo_seed_label_text(-7), "種 -7")

    def test_large_seed(self):
        self.assertEqual(neo_seed_label_text(2**31 - 1), "種 2147483647")

    def test_returns_str(self):
        self.assertIsInstance(neo_seed_label_text(1), str)

    def test_same_input_same_output(self):
        self.assertEqual(neo_seed_label_text(5), neo_seed_label_text(5))

    def test_different_seeds_differ(self):
        self.assertNotEqual(neo_seed_label_text(1), neo_seed_label_text(2))

    def test_one_digit_seed(self):
        self.assertEqual(neo_seed_label_text(9), "種 9")

    # 異常系: 型違いを確認する

    def test_rejects_bool_true(self):
        with self.assertRaises(TypeError):
            neo_seed_label_text(True)

    def test_rejects_bool_false(self):
        with self.assertRaises(TypeError):
            neo_seed_label_text(False)

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            neo_seed_label_text(1.0)

    def test_rejects_str(self):
        with self.assertRaises(TypeError):
            neo_seed_label_text("1")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_seed_label_text(None)

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            neo_seed_label_text([1])

    def test_rejects_dict(self):
        with self.assertRaises(TypeError):
            neo_seed_label_text({"seed": 1})

    def test_rejects_nan_float(self):
        with self.assertRaises(TypeError):
            neo_seed_label_text(float("nan"))


if __name__ == "__main__":
    unittest.main()
