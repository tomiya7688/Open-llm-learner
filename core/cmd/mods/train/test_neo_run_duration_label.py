import unittest

from neo_run_duration_label import run_duration_label


class RunDurationLabelTest(unittest.TestCase):
    # 正常系: 終了から開始を引いた秒数が表示されることを確認する

    def test_shows_difference_in_seconds(self):
        self.assertEqual(run_duration_label(10, 25), "所要 15 秒")

    # 範囲境界: 0 秒と同じ時刻の扱いを確認する

    def test_zero_length_and_zero_start(self):
        self.assertEqual(run_duration_label(0, 0), "所要 0 秒")
        self.assertEqual(run_duration_label(0, 7), "所要 7 秒")
        self.assertEqual(run_duration_label(5, 5), "所要 0 秒")

    # 拒否系: 負の値、終了が先、型違いを確認する

    def test_rejects_end_before_start(self):
        with self.assertRaises(ValueError):
            run_duration_label(10, 9)

    def test_rejects_negative_values(self):
        with self.assertRaises(ValueError):
            run_duration_label(-1, 5)
        with self.assertRaises(ValueError):
            run_duration_label(0, -1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            run_duration_label(True, 5)
        with self.assertRaises(TypeError):
            run_duration_label(0, False)
        with self.assertRaises(TypeError):
            run_duration_label(1.5, 5)
        with self.assertRaises(TypeError):
            run_duration_label(0, "5")


if __name__ == "__main__":
    unittest.main()
