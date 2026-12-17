import unittest

from neo_utilization_bar_text import utilization_bar_text


class UtilizationBarTextTest(unittest.TestCase):
    # 正常系: 典型的な使用率のバー表示を確認する

    def test_typical_value(self):
        self.assertEqual(utilization_bar_text(0.3), "■■■□□□□□□□ 30%")

    def test_rounds_cells_half_up(self):
        # 0.25 は 2.5 マスとなり、切り上げで 3 マスになる
        self.assertEqual(utilization_bar_text(0.25), "■■■□□□□□□□ 25%")

    # 境界値: 0 と 1 の両端、百分率の丸めを確認する

    def test_zero_and_full(self):
        self.assertEqual(utilization_bar_text(0.0), "□□□□□□□□□□ 0%")
        self.assertEqual(utilization_bar_text(1.0), "■■■■■■■■■■ 100%")

    def test_int_zero_and_one_are_accepted(self):
        self.assertEqual(utilization_bar_text(0), "□□□□□□□□□□ 0%")
        self.assertEqual(utilization_bar_text(1), "■■■■■■■■■■ 100%")

    def test_cells_and_percent_round_independently(self):
        self.assertEqual(utilization_bar_text(0.994), "■■■■■■■■■■ 99%")

    def test_half_step_rounds_up(self):
        self.assertEqual(utilization_bar_text(0.5), "■■■■■□□□□□ 50%")

    def test_bar_always_has_ten_cells(self):
        for ratio in (0.0, 0.1, 0.37, 0.8, 1.0):
            bar = utilization_bar_text(ratio).split(" ")[0]
            self.assertEqual(len(bar), 10)

    # 値エラー系: 範囲外と非有限は ValueError にする

    def test_out_of_range_raises_value_error(self):
        for ratio in (-0.01, 1.01, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                utilization_bar_text(ratio)

    # 型エラー系: 数値以外（bool を含む）は TypeError にする

    def test_rejects_wrong_types(self):
        for ratio in ("0.5", None, True):
            with self.assertRaises(TypeError):
                utilization_bar_text(ratio)


if __name__ == "__main__":
    unittest.main()
