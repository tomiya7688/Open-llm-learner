import unittest

from neo_kept_ratio_text import neo_kept_ratio_text


class NeoKeptRatioTextTest(unittest.TestCase):
    # 正常系: 整数切捨ての残存率を確認する

    def test_floors_percentage(self):
        self.assertEqual(neo_kept_ratio_text(2, 3), "残存 66%")
        self.assertEqual(neo_kept_ratio_text(0, 5), "残存 0%")
        self.assertEqual(neo_kept_ratio_text(5, 5), "残存 100%")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_kept_over_total(self):
        with self.assertRaises(ValueError):
            neo_kept_ratio_text(4, 3)

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_kept_ratio_text(-1, 3)
        with self.assertRaises(ValueError):
            neo_kept_ratio_text(0, 0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_kept_ratio_text(True, 3)
        with self.assertRaises(TypeError):
            neo_kept_ratio_text(1, 3.0)


if __name__ == "__main__":
    unittest.main()
