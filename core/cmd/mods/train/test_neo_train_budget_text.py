# neo_train_budget_text（U9416）の試験。標準ライブラリの unittest だけを使う。
import unittest

from neo_train_budget_text import neo_train_budget_text


class NeoTrainBudgetTextTest(unittest.TestCase):
    # 「上限 N.N 時間」の形にし、0 以下と型違いを拒否することを試験する

    # 試験名: 小数 1 桁の表示になる
    def test_formats_one_decimal(self):
        self.assertEqual(neo_train_budget_text(12.0), "上限 12.0 時間")
        self.assertEqual(neo_train_budget_text(0.25), "上限 0.2 時間")

    # 試験名: 0 以下は ValueError
    def test_zero_or_negative_raises_value_error(self):
        for hours in (0.0, -3.0):
            with self.subTest(hours=hours):
                with self.assertRaises(ValueError):
                    neo_train_budget_text(hours)

    # 試験名: 文字列と bool は TypeError
    def test_string_and_bool_raise_type_error(self):
        with self.assertRaises(TypeError):
            neo_train_budget_text("10")
        with self.assertRaises(TypeError):
            neo_train_budget_text(True)


if __name__ == "__main__":
    unittest.main()
