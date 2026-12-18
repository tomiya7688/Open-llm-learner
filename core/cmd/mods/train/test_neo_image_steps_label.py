import unittest

from neo_image_steps_label import neo_image_steps_label


class NeoImageStepsLabelTest(unittest.TestCase):
    # 正常系: 範囲内の両端と中間を確認する

    def test_labels_within_range(self):
        self.assertEqual(neo_image_steps_label(1), "1 ステップ")
        self.assertEqual(neo_image_steps_label(30), "30 ステップ")
        self.assertEqual(neo_image_steps_label(150), "150 ステップ")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_image_steps_label(0)
        with self.assertRaises(ValueError):
            neo_image_steps_label(151)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_image_steps_label(True)
        with self.assertRaises(TypeError):
            neo_image_steps_label(10.0)


if __name__ == "__main__":
    unittest.main()
