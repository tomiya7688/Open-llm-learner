# neo_train_budget_check（U9415）の試験。標準ライブラリの unittest だけを使う。
import unittest

from neo_train_budget_check import neo_train_budget_check


class NeoTrainBudgetCheckTest(unittest.TestCase):
    # 0.0 より大きく 720.0 以下は ok、範囲外は problems に入ることを試験する

    # 試験名: 上限の 720.0 と、0.0 より少し大きい値は ok
    def test_in_range_is_ok(self):
        self.assertEqual(neo_train_budget_check(720.0), {"ok": True, "problems": []})
        self.assertEqual(neo_train_budget_check(0.5), {"ok": True, "problems": []})

    # 試験名: 0.0 と 720.0 を超える値、NaN は ok が false で problems に 1 件入る
    def test_out_of_range_adds_problem(self):
        for hours in (0.0, -1.0, 720.1, float("nan"), float("inf")):
            with self.subTest(hours=hours):
                result = neo_train_budget_check(hours)
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 試験名: 文字列と bool は TypeError
    def test_string_and_bool_raise_type_error(self):
        with self.assertRaises(TypeError):
            neo_train_budget_check("10")
        with self.assertRaises(TypeError):
            neo_train_budget_check(True)


if __name__ == "__main__":
    unittest.main()
