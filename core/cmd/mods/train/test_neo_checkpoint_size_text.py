import unittest

from neo_checkpoint_size_text import checkpoint_size_line


class CheckpointSizeLineTest(unittest.TestCase):
    # 正常系: 整数化と件数の表示を確認する

    def test_rounds_size_and_shows_count(self):
        self.assertEqual(checkpoint_size_line(530.0, 5), "合計 530MB（5 件）")

    def test_rounds_half_up(self):
        self.assertEqual(checkpoint_size_line(529.5, 0), "合計 530MB（0 件）")
        self.assertEqual(checkpoint_size_line(529.4, 2), "合計 529MB（2 件）")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative_or_nonfinite_size(self):
        with self.assertRaises(ValueError):
            checkpoint_size_line(-1.0, 1)
        with self.assertRaises(ValueError):
            checkpoint_size_line(float("inf"), 1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            checkpoint_size_line(True, 1)
        with self.assertRaises(TypeError):
            checkpoint_size_line(10.0, 1.0)


if __name__ == "__main__":
    unittest.main()
