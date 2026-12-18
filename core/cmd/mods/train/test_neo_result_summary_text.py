import unittest

from neo_result_summary_text import neo_result_summary_text


class NeoResultSummaryTextTest(unittest.TestCase):
    # 正常系: 小数 4 桁の表示を確認する

    def test_shows_loss_and_score_with_four_decimals(self):
        self.assertEqual(neo_result_summary_text(0.1234, 0.567), "損失 0.1234 / 評価 0.5670")

    def test_rounds_to_four_decimals(self):
        self.assertEqual(neo_result_summary_text(2.0, -0.123456), "損失 2.0000 / 評価 -0.1235")

    # 拒否系: 範囲外・非有限・型違いを確認する

    def test_rejects_negative_loss(self):
        with self.assertRaises(ValueError):
            neo_result_summary_text(-0.1, 0.5)

    def test_rejects_nonfinite_values(self):
        with self.assertRaises(ValueError):
            neo_result_summary_text(float("nan"), 0.5)
        with self.assertRaises(ValueError):
            neo_result_summary_text(0.1, float("inf"))

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_result_summary_text(True, 0.5)
        with self.assertRaises(TypeError):
            neo_result_summary_text(0.1, "0.5")


if __name__ == "__main__":
    unittest.main()
