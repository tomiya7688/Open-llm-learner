import unittest

from neo_warmup_step_text import warmup_remaining_text


class WarmupRemainingTextTest(unittest.TestCase):
    # 正常系: 残りステップの表示と完了の表示を確認する

    def test_shows_remaining_steps(self):
        self.assertEqual(warmup_remaining_text(120), "残り 120 ステップ")

    def test_zero_shows_completed(self):
        self.assertEqual(warmup_remaining_text(0), "ウォームアップ完了")

    def test_one_step_is_singular_form_without_suffix_change(self):
        self.assertEqual(warmup_remaining_text(1), "残り 1 ステップ")

    def test_thousand_steps_has_no_separator(self):
        self.assertEqual(warmup_remaining_text(1000), "残り 1000 ステップ")

    def test_ten_thousand_steps(self):
        self.assertEqual(warmup_remaining_text(10000), "残り 10000 ステップ")

    def test_five_steps(self):
        self.assertEqual(warmup_remaining_text(5), "残り 5 ステップ")

    def test_ninety_nine_steps(self):
        self.assertEqual(warmup_remaining_text(99), "残り 99 ステップ")

    def test_two_steps(self):
        self.assertEqual(warmup_remaining_text(2), "残り 2 ステップ")

    # 拒否系: 負の値と型違いを確認する

    def test_rejects_negative_one(self):
        with self.assertRaises(ValueError):
            warmup_remaining_text(-1)

    def test_rejects_large_negative(self):
        with self.assertRaises(ValueError):
            warmup_remaining_text(-100)

    def test_rejects_bool_true(self):
        with self.assertRaises(TypeError):
            warmup_remaining_text(True)

    def test_rejects_bool_false(self):
        with self.assertRaises(TypeError):
            warmup_remaining_text(False)

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            warmup_remaining_text(1.5)

    def test_rejects_integral_float(self):
        with self.assertRaises(TypeError):
            warmup_remaining_text(3.0)

    def test_rejects_string(self):
        with self.assertRaises(TypeError):
            warmup_remaining_text("10")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            warmup_remaining_text(None)


if __name__ == "__main__":
    unittest.main()
