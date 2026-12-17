import unittest

from neo_offload_budget_text import offload_budget_line


class OffloadBudgetLineTest(unittest.TestCase):
    # 正常系: 通常の表示と割合の丸めを確認する

    def test_shows_usage_limit_and_percent(self):
        self.assertEqual(offload_budget_line(900, 1000), "退避 900 MB / 上限 1000 MB（90%）")

    def test_rounds_percent_half_up(self):
        # 1/200 は 0.5% なので 1% になる
        self.assertEqual(offload_budget_line(1, 200), "退避 1 MB / 上限 200 MB（1%）")
        # 2/3 は 66.67% なので 67% になる
        self.assertEqual(offload_budget_line(2, 3), "退避 2 MB / 上限 3 MB（67%）")

    # 境界値: 0 と上限ちょうどを確認する

    def test_zero_usage_and_exact_limit(self):
        self.assertEqual(offload_budget_line(0, 1000), "退避 0 MB / 上限 1000 MB（0%）")
        # 上限ちょうどは超過ではなく 100% として表示する
        self.assertEqual(offload_budget_line(1000, 1000), "退避 1000 MB / 上限 1000 MB（100%）")

    def test_over_limit_is_reported_as_exceeded(self):
        self.assertEqual(offload_budget_line(1200, 1000), "上限超過（1200 MB / 1000 MB）")

    # 型エラー: bool と float を拒否することを確認する

    def test_rejects_bool_and_float(self):
        with self.assertRaises(TypeError):
            offload_budget_line(True, 1000)
        with self.assertRaises(TypeError):
            offload_budget_line(900, 1000.0)

    # 値エラー: 範囲外の値を拒否することを確認する

    def test_rejects_negative_usage_and_small_limit(self):
        with self.assertRaises(ValueError):
            offload_budget_line(-1, 1000)
        with self.assertRaises(ValueError):
            offload_budget_line(0, 0)


if __name__ == "__main__":
    unittest.main()
