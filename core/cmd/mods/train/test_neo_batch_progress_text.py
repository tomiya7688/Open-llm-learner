import unittest

from neo_batch_progress_text import batch_progress_text


class BatchProgressTextTest(unittest.TestCase):
    # 正常系: 現在と総数の表示を確認する

    def test_shows_progress(self):
        self.assertEqual(batch_progress_text(120, 500), "120/500 バッチ")

    def test_zero_current_is_allowed(self):
        self.assertEqual(batch_progress_text(0, 500), "0/500 バッチ")

    def test_current_equal_total_is_allowed(self):
        self.assertEqual(batch_progress_text(500, 500), "500/500 バッチ")

    def test_single_batch_done(self):
        self.assertEqual(batch_progress_text(1, 1), "1/1 バッチ")

    def test_single_batch_not_started(self):
        self.assertEqual(batch_progress_text(0, 1), "0/1 バッチ")

    def test_near_end(self):
        self.assertEqual(batch_progress_text(499, 500), "499/500 バッチ")

    def test_large_total(self):
        self.assertEqual(batch_progress_text(250, 1000), "250/1000 バッチ")

    def test_small_total(self):
        self.assertEqual(batch_progress_text(7, 8), "7/8 バッチ")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_zero_total(self):
        with self.assertRaises(ValueError):
            batch_progress_text(0, 0)

    def test_rejects_negative_total(self):
        with self.assertRaises(ValueError):
            batch_progress_text(0, -5)

    def test_rejects_negative_current(self):
        with self.assertRaises(ValueError):
            batch_progress_text(-1, 500)

    def test_rejects_current_over_total(self):
        with self.assertRaises(ValueError):
            batch_progress_text(501, 500)

    def test_rejects_current_over_one_total(self):
        with self.assertRaises(ValueError):
            batch_progress_text(2, 1)

    def test_rejects_bool_current(self):
        with self.assertRaises(TypeError):
            batch_progress_text(True, 500)

    def test_rejects_bool_total(self):
        with self.assertRaises(TypeError):
            batch_progress_text(1, True)

    def test_rejects_float_current(self):
        with self.assertRaises(TypeError):
            batch_progress_text(120.0, 500)

    def test_rejects_string_total(self):
        with self.assertRaises(TypeError):
            batch_progress_text(120, "500")


if __name__ == "__main__":
    unittest.main()
