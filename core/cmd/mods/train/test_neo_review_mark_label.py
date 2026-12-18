import unittest

from neo_review_mark_label import neo_review_mark_label


class NeoReviewMarkLabelTest(unittest.TestCase):
    # 正常系: 三つの判定を日本語にする

    def test_maps_verdicts_to_labels(self):
        self.assertEqual(neo_review_mark_label("pass"), "合格")
        self.assertEqual(neo_review_mark_label("warn"), "注意")
        self.assertEqual(neo_review_mark_label("fail"), "不合格")

    # 拒否系: 範囲外は ValueError、型違いは TypeError になる

    def test_rejects_unknown_verdict(self):
        with self.assertRaises(ValueError):
            neo_review_mark_label("PASS")
        with self.assertRaises(ValueError):
            neo_review_mark_label("skip")

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            neo_review_mark_label(None)


if __name__ == "__main__":
    unittest.main()
