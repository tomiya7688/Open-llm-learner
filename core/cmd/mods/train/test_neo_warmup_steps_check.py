import unittest

from neo_warmup_steps_check import neo_warmup_steps_check


class WarmupStepsCheckTest(unittest.TestCase):
    # 正常系: 総ステップ以下は ok、超えたら問題を返すことを確認する

    def test_warmup_within_total_is_ok(self):
        self.assertEqual(
            neo_warmup_steps_check(100, 1000), {"ok": True, "problems": []}
        )

    def test_warmup_over_total_reports_problem(self):
        self.assertEqual(
            neo_warmup_steps_check(2000, 1000),
            {"ok": False, "problems": ["ウォームアップが長すぎる"]},
        )

    # 範囲境界: ウォームアップ 0、ウォームアップと総ステップが同数、総ステップ 1 を確認する

    def test_boundaries(self):
        self.assertTrue(neo_warmup_steps_check(0, 1)["ok"])
        self.assertTrue(neo_warmup_steps_check(1000, 1000)["ok"])
        self.assertFalse(neo_warmup_steps_check(1001, 1000)["ok"])

    def test_below_minimum_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_warmup_steps_check(-1, 10)
        with self.assertRaises(ValueError):
            neo_warmup_steps_check(0, 0)

    # 型エラー: bool・float・文字列を確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_warmup_steps_check(True, 10)
        with self.assertRaises(TypeError):
            neo_warmup_steps_check(1, False)
        with self.assertRaises(TypeError):
            neo_warmup_steps_check(10.0, 100)
        with self.assertRaises(TypeError):
            neo_warmup_steps_check(10, "100")


if __name__ == "__main__":
    unittest.main()
