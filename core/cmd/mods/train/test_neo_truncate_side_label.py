import unittest

from neo_truncate_side_label import truncate_side_label


class TruncateSideLabelTest(unittest.TestCase):
    # 正常系: 切り詰める位置が表示の語になることを確認する

    def test_left_and_right_map_to_labels(self):
        self.assertEqual(truncate_side_label("left"), "左から")
        self.assertEqual(truncate_side_label("right"), "右から")

    # 拒否系: 未知の位置と型違いを確認する

    def test_rejects_unknown_side(self):
        with self.assertRaises(ValueError):
            truncate_side_label("middle")
        with self.assertRaises(ValueError):
            truncate_side_label("Left")

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            truncate_side_label(None)
        with self.assertRaises(TypeError):
            truncate_side_label(0)


if __name__ == "__main__":
    unittest.main()
