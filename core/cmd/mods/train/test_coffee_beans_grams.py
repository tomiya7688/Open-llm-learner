import unittest

from coffee_beans_grams import coffee_beans_grams


class CoffeeBeansGramsTest(unittest.TestCase):
    # 代表的な値で、式 杯数 × 10 × 係数 と係数の対応を確かめる
    def test_normal_values(self):
        self.assertEqual(coffee_beans_grams(1, "普通")["値"], 10.0)
        self.assertEqual(coffee_beans_grams(2, "薄い")["値"], 18.0)
        self.assertEqual(coffee_beans_grams(3, "濃い")["値"], 36.0)
        self.assertEqual(coffee_beans_grams(12, "濃い")["値"], 144.0)

    # 負の値や範囲外の入力、未知の濃さは ValueError
    def test_out_of_range_raises(self):
        for cups in [0, 13, -1, 2.5, True]:
            with self.assertRaises(ValueError):
                coffee_beans_grams(cups, "普通")
        with self.assertRaises(ValueError):
            coffee_beans_grams(2, "深い")

    # 結果は float で、表示はグラムを表す小数第一位の形
    def test_result_type_and_display(self):
        result = coffee_beans_grams(3, "濃い")
        self.assertIsInstance(result["値"], float)
        self.assertEqual(result["表示"], "36.0 g")


if __name__ == "__main__":
    unittest.main()
