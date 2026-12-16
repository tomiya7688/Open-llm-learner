#!/usr/bin/env python3
# utility_compare.compare_months の試験。前月との差と割合（小数第一位）と、不正な入力の ValueError を確かめる。
import unittest
from decimal import Decimal

from utility_compare import compare_months


class CompareMonthsTest(unittest.TestCase):
    # {"責務":{"CompareMonthsTest":"compare_months の差と割合の計算、不正入力の扱いを試験する"},"フィールド":{}}

    def test_前月との差と割合を小数第一位で返す(self):
        # 今月 5500 円、前月 5000 円なら差は 500 円で、増加は 10.0％
        result = compare_months(5500, 5000)
        self.assertEqual(result["difference"], 500)
        self.assertEqual(result["percent"], Decimal("10.0"))
        # 今月 4000 円、前月 6000 円なら差は -2000 円で、減少は -33.3％（小数第二位以下は四捨五入）
        result = compare_months(4000, 6000)
        self.assertEqual(result["difference"], -2000)
        self.assertEqual(result["percent"], Decimal("-33.3"))
        # 0.05％ 相当は四捨五入で 0.1％（ROUND_HALF_UP）
        result = compare_months(10005, 10000)
        self.assertEqual(result["percent"], Decimal("0.1"))

    def test_前月が0円ならValueError(self):
        with self.assertRaises(ValueError):
            compare_months(1000, 0)

    def test_金額が負や整数でないならValueError(self):
        with self.assertRaises(ValueError):
            compare_months(-1, 100)
        with self.assertRaises(ValueError):
            compare_months(100, 1.5)
        # bool は金額として受け付けない
        with self.assertRaises(ValueError):
            compare_months(True, 100)


if __name__ == "__main__":
    unittest.main()
