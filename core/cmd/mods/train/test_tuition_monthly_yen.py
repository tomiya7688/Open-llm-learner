# tuition_monthly_yen（U5418）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"塾の月謝の月割の計算、切り上げ、拒否する入力、結果の型と表示を試験する"}}
import unittest

from tuition_monthly_yen import tuition_monthly_yen


class TuitionMonthlyYenTest(unittest.TestCase):
    # {"責務":{"TuitionMonthlyYenTest":"tuition_monthly_yen の計算結果・切り上げ・拒否する入力・表示を試験する"}}

    # 試験名: 代表的な値で月割を求める
    def test_representative_values(self):
        # 1200000 円を 12 か月で割ると 100000 円
        self.assertEqual(tuition_monthly_yen(1200000, 12), 100000)
        # 100000 円を 3 か月で割ると 33333.33 円で、切り上げて 33334 円
        self.assertEqual(tuition_monthly_yen(100000, 3), 33334)

    # 試験名: 上限の費用は切り上げて求める
    def test_maximum_fee_rounds_up(self):
        # 5000000 円を 12 か月で割ると 416666.67 円で、切り上げて 416667 円
        self.assertEqual(tuition_monthly_yen(5000000, 12), 416667)

    # 試験名: 費用 0 は 0 円を返す
    def test_zero_fee_returns_zero(self):
        self.assertEqual(tuition_monthly_yen(0, 5), 0)

    # 試験名: 費用や月数が範囲外、または負の値なら ValueError
    def test_rejects_out_of_range_and_negative(self):
        with self.assertRaises(ValueError):
            tuition_monthly_yen(-1, 12)
        with self.assertRaises(ValueError):
            tuition_monthly_yen(5000001, 12)
        with self.assertRaises(ValueError):
            tuition_monthly_yen(100000, 0)
        with self.assertRaises(ValueError):
            tuition_monthly_yen(100000, 13)

    # 試験名: 整数でない値・bool は ValueError
    def test_rejects_non_integer(self):
        with self.assertRaises(ValueError):
            tuition_monthly_yen(100000, 1.5)
        with self.assertRaises(ValueError):
            tuition_monthly_yen(True, 12)
        with self.assertRaises(ValueError):
            tuition_monthly_yen("100000", 12)

    # 試験名: 結果は整数で、単位（円）を付けて表示できる
    def test_result_type_and_display(self):
        result = tuition_monthly_yen(100000, 3)
        self.assertIsInstance(result, int)
        self.assertEqual(f"{result} 円", "33334 円")


if __name__ == "__main__":
    unittest.main()
