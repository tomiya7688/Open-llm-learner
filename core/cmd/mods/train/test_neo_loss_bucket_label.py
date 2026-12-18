import unittest

from neo_loss_bucket_label import neo_loss_bucket_label


class NeoLossBucketLabelTest(unittest.TestCase):
    # 正常系: 各区分の表示を確認する

    def test_low_below_one(self):
        self.assertEqual(neo_loss_bucket_label(0.0), "低い")
        self.assertEqual(neo_loss_bucket_label(0.99), "低い")

    def test_middle_from_one_to_below_three(self):
        self.assertEqual(neo_loss_bucket_label(1.0), "中くらい")
        self.assertEqual(neo_loss_bucket_label(2.99), "中くらい")

    def test_high_from_three(self):
        self.assertEqual(neo_loss_bucket_label(3.0), "高い")
        self.assertEqual(neo_loss_bucket_label(10), "高い")

    # 拒否系: 範囲外・非有限・型違いを確認する

    def test_rejects_negative_or_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_loss_bucket_label(-0.5)
        with self.assertRaises(ValueError):
            neo_loss_bucket_label(float("inf"))

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_loss_bucket_label(True)
        with self.assertRaises(TypeError):
            neo_loss_bucket_label("1.0")


if __name__ == "__main__":
    unittest.main()
