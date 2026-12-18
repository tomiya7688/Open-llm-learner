import unittest

from neo_pad_side_label import pad_side_label


class PadSideLabelTest(unittest.TestCase):
    # 正常系: 詰め物の位置が表示の語になることを確認する

    def test_left_and_right_map_to_labels(self):
        self.assertEqual(pad_side_label("left"), "左")
        self.assertEqual(pad_side_label("right"), "右")

    # 拒否系: 未知の位置と型違いを確認する

    def test_rejects_unknown_side(self):
        with self.assertRaises(ValueError):
            pad_side_label("center")
        with self.assertRaises(ValueError):
            pad_side_label("")

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            pad_side_label(None)
        with self.assertRaises(TypeError):
            pad_side_label(True)


if __name__ == "__main__":
    unittest.main()
