# bottle_refills（U5325）の試験。代表的な値・範囲外の入力・表示の形を確かめる。
import unittest

from bottle_refills import bottle_refills, format_refills


class BottleRefillsTest(unittest.TestCase):
    # 代表的な値で、飲む量 ÷ 容量を切り上げた回数になるかを確かめる
    def test_representative_values(self):
        # 1.5 ÷ 0.5 = 3 ちょうど
        self.assertEqual(bottle_refills(1.5, 0.5), 3)
        # 2.0 ÷ 0.7 ≒ 2.86 → 切り上げて 3
        self.assertEqual(bottle_refills(2.0, 0.7), 3)
        # 0.3 ÷ 0.1 = 3 ちょうど（浮動小数の誤差で 4 にならない）
        self.assertEqual(bottle_refills(0.3, 0.1), 3)
        # 上限の 20 リットルを 0.1 リットルの水筒で入れる: 200 回
        self.assertEqual(bottle_refills(20, 0.1), 200)

    # 容量・飲む量の範囲外、数値でない入力は ValueError
    def test_out_of_range_or_invalid_raises(self):
        for drink, bottle in [(0, 0.5), (-1, 0.5), (20.1, 0.5), (1.5, 0.09), (1.5, 0), (1.5, -0.5)]:
            with self.subTest(drink=drink, bottle=bottle):
                with self.assertRaises(ValueError):
                    bottle_refills(drink, bottle)
        for drink, bottle in [(None, 0.5), (1.5, "0.5"), (True, 0.5)]:
            with self.subTest(drink=drink, bottle=bottle):
                with self.assertRaises(ValueError):
                    bottle_refills(drink, bottle)

    # 結果は整数で、表示は「回」を付けた文字列になる
    def test_result_type_and_display(self):
        refills = bottle_refills(2.0, 0.7)
        self.assertIsInstance(refills, int)
        self.assertEqual(format_refills(refills), "3回")
        with self.assertRaises(ValueError):
            format_refills(3.0)


if __name__ == "__main__":
    unittest.main()
