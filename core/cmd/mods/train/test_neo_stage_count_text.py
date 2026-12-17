import unittest

from neo_stage_count_text import stage_count_line


class StageCountLineTest(unittest.TestCase):
    # 正常系: 段階数の表示を確認する

    def test_shows_count(self):
        self.assertEqual(stage_count_line(3), "段階 3 件")

    def test_minimum_count_is_one(self):
        self.assertEqual(stage_count_line(1), "段階 1 件")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_zero_and_negative(self):
        with self.assertRaises(ValueError):
            stage_count_line(0)
        with self.assertRaises(ValueError):
            stage_count_line(-2)

    def test_rejects_bool_and_float(self):
        with self.assertRaises(TypeError):
            stage_count_line(True)
        with self.assertRaises(TypeError):
            stage_count_line(2.0)


if __name__ == "__main__":
    unittest.main()
