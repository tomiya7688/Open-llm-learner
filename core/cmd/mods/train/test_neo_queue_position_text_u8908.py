import unittest

from neo_queue_position_text_u8908 import queue_position_text


class QueuePositionTextTest(unittest.TestCase):
    # 正常系: 待ちの位置が日本語の一行になることを確認する

    def test_shows_position(self):
        self.assertEqual(queue_position_text(3), "順番待ち 3 番目")

    # 範囲境界: 最小値 1 と 0 以下の扱いを確認する

    def test_minimum_position_is_one(self):
        self.assertEqual(queue_position_text(1), "順番待ち 1 番目")

    def test_rejects_zero_and_negative(self):
        with self.assertRaises(ValueError):
            queue_position_text(0)
        with self.assertRaises(ValueError):
            queue_position_text(-1)

    # 拒否系: 型違い（bool を含む）を確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            queue_position_text(True)
        with self.assertRaises(TypeError):
            queue_position_text(2.0)
        with self.assertRaises(TypeError):
            queue_position_text("2")


if __name__ == "__main__":
    unittest.main()
