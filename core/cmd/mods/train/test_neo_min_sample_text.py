import unittest

from neo_min_sample_text import neo_min_sample_text


class NeoMinSampleTextTest(unittest.TestCase):
    # 正常系: 件数の表示を確認する

    def test_shows_minimum_count(self):
        self.assertEqual(neo_min_sample_text(20), "最低 20 件")

    def test_accepts_one(self):
        self.assertEqual(neo_min_sample_text(1), "最低 1 件")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_zero_or_negative(self):
        with self.assertRaises(ValueError):
            neo_min_sample_text(0)
        with self.assertRaises(ValueError):
            neo_min_sample_text(-3)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_min_sample_text(True)
        with self.assertRaises(TypeError):
            neo_min_sample_text(2.0)


if __name__ == "__main__":
    unittest.main()
