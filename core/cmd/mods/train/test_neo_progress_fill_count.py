import unittest

from neo_progress_fill_count import neo_progress_fill_count


class NeoProgressFillCountTest(unittest.TestCase):
    # 正常系: 割合から埋める数を整数切捨てで求める

    def test_fill_count_truncates(self):
        self.assertEqual(neo_progress_fill_count(50, 10), 5)
        self.assertEqual(neo_progress_fill_count(33, 10), 3)
        self.assertEqual(neo_progress_fill_count(99, 10), 9)

    def test_boundaries(self):
        self.assertEqual(neo_progress_fill_count(0, 1), 0)
        self.assertEqual(neo_progress_fill_count(100, 80), 80)

    # 拒否系: 範囲外は ValueError、型違いは TypeError にする

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_progress_fill_count(101, 10)
        with self.assertRaises(ValueError):
            neo_progress_fill_count(-1, 10)
        with self.assertRaises(ValueError):
            neo_progress_fill_count(50, 0)
        with self.assertRaises(ValueError):
            neo_progress_fill_count(50, 81)

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_progress_fill_count(50.0, 10)
        with self.assertRaises(TypeError):
            neo_progress_fill_count(True, 10)
        with self.assertRaises(TypeError):
            neo_progress_fill_count(50, "10")


if __name__ == "__main__":
    unittest.main()
