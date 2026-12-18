import unittest

from neo_progress_bar_text_u9054 import neo_progress_bar_text_u9054


class NeoProgressBarTextU9054Test(unittest.TestCase):
    # 正常系: 割合に応じて「#」と「-」を並べる

    def test_half_bar(self):
        self.assertEqual(neo_progress_bar_text_u9054(0.5, 10), "#####-----")

    # 境界: 0 と 1、小数の誤差を含む割合

    def test_empty_and_full_bar(self):
        self.assertEqual(neo_progress_bar_text_u9054(0.0, 4), "----")
        self.assertEqual(neo_progress_bar_text_u9054(1.0, 4), "####")

    def test_fraction_is_floored(self):
        # 0.29 × 40 = 11.6 は切り捨てて 11 個埋まる
        self.assertEqual(neo_progress_bar_text_u9054(0.29, 40).count("#"), 11)
        self.assertEqual(neo_progress_bar_text_u9054(0.75, 40).count("#"), 30)

    def test_width_one(self):
        self.assertEqual(neo_progress_bar_text_u9054(0.9, 1), "-")
        self.assertEqual(neo_progress_bar_text_u9054(1.0, 1), "#")

    # 拒否系: 割合や幅の範囲外は ValueError

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_progress_bar_text_u9054(-0.1, 10)
        with self.assertRaises(ValueError):
            neo_progress_bar_text_u9054(1.1, 10)
        with self.assertRaises(ValueError):
            neo_progress_bar_text_u9054(0.5, 0)
        with self.assertRaises(ValueError):
            neo_progress_bar_text_u9054(0.5, 41)

    # 型エラー: 型違い（bool を含む）は TypeError

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            neo_progress_bar_text_u9054(1, 10)
        with self.assertRaises(TypeError):
            neo_progress_bar_text_u9054("0.5", 10)
        with self.assertRaises(TypeError):
            neo_progress_bar_text_u9054(0.5, 10.0)
        with self.assertRaises(TypeError):
            neo_progress_bar_text_u9054(True, 10)
        with self.assertRaises(TypeError):
            neo_progress_bar_text_u9054(0.5, True)


if __name__ == "__main__":
    unittest.main()
