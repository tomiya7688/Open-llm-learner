import unittest

from neo_progress_percent_text import neo_progress_percent_text


class NeoProgressPercentTextTest(unittest.TestCase):
    # 正常系: 完了数と総数から割合を出す

    def test_formats_percent(self):
        self.assertEqual(neo_progress_percent_text(1, 2), "50%")
        self.assertEqual(neo_progress_percent_text(3, 4), "75%")

    # 境界: 0%、100%、切り捨て

    def test_boundaries(self):
        self.assertEqual(neo_progress_percent_text(0, 5), "0%")
        self.assertEqual(neo_progress_percent_text(5, 5), "100%")

    def test_floors_fraction(self):
        self.assertEqual(neo_progress_percent_text(1, 3), "33%")
        self.assertEqual(neo_progress_percent_text(2, 3), "66%")

    # 拒否系: 総数や完了数の範囲外は ValueError

    def test_rejects_invalid_total(self):
        with self.assertRaises(ValueError):
            neo_progress_percent_text(0, 0)

    def test_rejects_done_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_progress_percent_text(-1, 5)
        with self.assertRaises(ValueError):
            neo_progress_percent_text(6, 5)

    # 型エラー: int 以外（bool を含む）は TypeError

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            neo_progress_percent_text(1.0, 2)
        with self.assertRaises(TypeError):
            neo_progress_percent_text(1, "2")
        with self.assertRaises(TypeError):
            neo_progress_percent_text(True, 2)
        with self.assertRaises(TypeError):
            neo_progress_percent_text(1, False)


if __name__ == "__main__":
    unittest.main()
