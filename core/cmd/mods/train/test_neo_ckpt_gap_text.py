import unittest

from neo_ckpt_gap_text import neo_ckpt_gap_text


class NeoCkptGapTextTest(unittest.TestCase):
    # 正常系: 差の計算と表示を確認する

    def test_same_step_is_zero(self):
        self.assertEqual(neo_ckpt_gap_text(100, 100), "0 ステップ前に保存")

    def test_gap_of_one_step(self):
        self.assertEqual(neo_ckpt_gap_text(100, 101), "1 ステップ前に保存")

    def test_gap_of_hundred_steps(self):
        self.assertEqual(neo_ckpt_gap_text(200, 300), "100 ステップ前に保存")

    def test_starts_from_zero(self):
        self.assertEqual(neo_ckpt_gap_text(0, 50), "50 ステップ前に保存")

    def test_both_zero(self):
        self.assertEqual(neo_ckpt_gap_text(0, 0), "0 ステップ前に保存")

    def test_large_gap(self):
        self.assertEqual(neo_ckpt_gap_text(5, 1000), "995 ステップ前に保存")

    def test_returns_string(self):
        self.assertIsInstance(neo_ckpt_gap_text(1, 2), str)

    def test_uses_current_minus_previous(self):
        self.assertEqual(neo_ckpt_gap_text(7, 20), "13 ステップ前に保存")

    # 異常系: 範囲外と型違いを確認する

    def test_rejects_negative_prev_step(self):
        with self.assertRaises(ValueError):
            neo_ckpt_gap_text(-1, 5)

    def test_rejects_negative_cur_step(self):
        with self.assertRaises(ValueError):
            neo_ckpt_gap_text(0, -5)

    def test_rejects_cur_smaller_than_prev(self):
        with self.assertRaises(ValueError):
            neo_ckpt_gap_text(100, 99)

    def test_rejects_float_prev_step(self):
        with self.assertRaises(TypeError):
            neo_ckpt_gap_text(1.0, 5)

    def test_rejects_float_cur_step(self):
        with self.assertRaises(TypeError):
            neo_ckpt_gap_text(1, 5.0)

    def test_rejects_bool_prev_step(self):
        with self.assertRaises(TypeError):
            neo_ckpt_gap_text(True, 5)

    def test_rejects_bool_cur_step(self):
        with self.assertRaises(TypeError):
            neo_ckpt_gap_text(1, False)

    def test_rejects_string_argument(self):
        with self.assertRaises(TypeError):
            neo_ckpt_gap_text("1", 5)


if __name__ == "__main__":
    unittest.main()
