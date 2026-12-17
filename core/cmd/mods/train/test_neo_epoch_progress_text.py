import unittest

from neo_epoch_progress_text import epoch_progress_text


class EpochProgressTextTest(unittest.TestCase):
    # 正常系: 現在と総数の表示を確認する

    def test_shows_progress(self):
        self.assertEqual(epoch_progress_text(3, 10), "3/10 エポック")

    def test_zero_current_is_allowed(self):
        self.assertEqual(epoch_progress_text(0, 10), "0/10 エポック")

    def test_current_equal_total_is_allowed(self):
        self.assertEqual(epoch_progress_text(10, 10), "10/10 エポック")

    def test_single_epoch_done(self):
        self.assertEqual(epoch_progress_text(1, 1), "1/1 エポック")

    def test_single_epoch_not_started(self):
        self.assertEqual(epoch_progress_text(0, 1), "0/1 エポック")

    def test_middle_value(self):
        self.assertEqual(epoch_progress_text(5, 7), "5/7 エポック")

    def test_near_end(self):
        self.assertEqual(epoch_progress_text(9, 10), "9/10 エポック")

    def test_large_total(self):
        self.assertEqual(epoch_progress_text(120, 500), "120/500 エポック")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_zero_total(self):
        with self.assertRaises(ValueError):
            epoch_progress_text(0, 0)

    def test_rejects_negative_total(self):
        with self.assertRaises(ValueError):
            epoch_progress_text(0, -1)

    def test_rejects_negative_current(self):
        with self.assertRaises(ValueError):
            epoch_progress_text(-1, 10)

    def test_rejects_current_over_total(self):
        with self.assertRaises(ValueError):
            epoch_progress_text(11, 10)

    def test_rejects_current_over_one_total(self):
        with self.assertRaises(ValueError):
            epoch_progress_text(2, 1)

    def test_rejects_bool_current(self):
        with self.assertRaises(TypeError):
            epoch_progress_text(True, 10)

    def test_rejects_bool_total(self):
        with self.assertRaises(TypeError):
            epoch_progress_text(1, False)

    def test_rejects_float_current(self):
        with self.assertRaises(TypeError):
            epoch_progress_text(3.0, 10)

    def test_rejects_string_total(self):
        with self.assertRaises(TypeError):
            epoch_progress_text(3, "10")


if __name__ == "__main__":
    unittest.main()
