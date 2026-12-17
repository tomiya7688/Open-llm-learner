import unittest

from neo_done_badge_text import done_badge_text


class DoneBadgeTextTest(unittest.TestCase):
    # 正常系: 0 件と 1 件以上の表示を確認する

    def test_zero_shows_none(self):
        self.assertEqual(done_badge_text(0), "完了なし")

    def test_three_shows_count(self):
        self.assertEqual(done_badge_text(3), "完了 3 件")

    def test_one_shows_count(self):
        self.assertEqual(done_badge_text(1), "完了 1 件")

    def test_large_count(self):
        self.assertEqual(done_badge_text(1000), "完了 1000 件")

    def test_boundary_just_above_zero(self):
        self.assertEqual(done_badge_text(2), "完了 2 件")

    def test_output_is_str(self):
        self.assertIsInstance(done_badge_text(4), str)

    def test_zero_is_not_count_text(self):
        self.assertNotEqual(done_badge_text(0), "完了 0 件")

    def test_each_value_is_independent(self):
        self.assertEqual(done_badge_text(7), "完了 7 件")
        self.assertEqual(done_badge_text(0), "完了なし")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            done_badge_text(-1)

    def test_rejects_large_negative(self):
        with self.assertRaises(ValueError):
            done_badge_text(-50)

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            done_badge_text(True)
        with self.assertRaises(TypeError):
            done_badge_text(False)

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            done_badge_text(2.0)

    def test_rejects_str(self):
        with self.assertRaises(TypeError):
            done_badge_text("2")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            done_badge_text(None)


if __name__ == "__main__":
    unittest.main()
