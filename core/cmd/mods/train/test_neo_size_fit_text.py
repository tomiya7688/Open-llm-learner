import unittest

from neo_size_fit_text import neo_size_fit_text


class NeoSizeFitTextTest(unittest.TestCase):
    # 正常系: 入る・入らない・境界値を確認する

    def test_fits_when_size_is_within_free_space(self):
        self.assertEqual(neo_size_fit_text(4.0, 10.0), "入る")

    def test_fits_on_boundary(self):
        self.assertEqual(neo_size_fit_text(10.0, 10.0), "入る")

    def test_does_not_fit_when_size_exceeds_free_space(self):
        self.assertEqual(neo_size_fit_text(10.5, 10.0), "入らない")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative_or_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_size_fit_text(-1.0, 10.0)
        with self.assertRaises(ValueError):
            neo_size_fit_text(1.0, float("nan"))
        with self.assertRaises(ValueError):
            neo_size_fit_text(float("inf"), 10.0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_size_fit_text(True, 10.0)
        with self.assertRaises(TypeError):
            neo_size_fit_text(1.0, "10")


if __name__ == "__main__":
    unittest.main()
