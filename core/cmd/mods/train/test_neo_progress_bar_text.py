import unittest

from neo_progress_bar_text import neo_progress_bar_text


class NeoProgressBarTextTest(unittest.TestCase):
    # 正常系: 埋まり方と割合の表示を確認する

    def test_empty_and_full_bar(self):
        self.assertEqual(neo_progress_bar_text(0, 8), "[........] 0%")
        self.assertEqual(neo_progress_bar_text(100, 8), "[########] 100%")

    def test_floors_filled_count(self):
        self.assertEqual(neo_progress_bar_text(50, 8), "[####....] 50%")
        self.assertEqual(neo_progress_bar_text(49, 8), "[###.....] 49%")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_progress_bar_text(-1, 8)
        with self.assertRaises(ValueError):
            neo_progress_bar_text(101, 8)
        with self.assertRaises(ValueError):
            neo_progress_bar_text(50, 3)
        with self.assertRaises(ValueError):
            neo_progress_bar_text(50, 41)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_progress_bar_text(True, 8)
        with self.assertRaises(TypeError):
            neo_progress_bar_text(50, 8.0)


if __name__ == "__main__":
    unittest.main()
