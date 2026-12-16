# water_bill（U4709）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"水道代の計算、区分の検査、使用量の検査を試験する"}}
import unittest

from water_bill import water_bill_yen


class WaterBillYenTest(unittest.TestCase):
    # {"責務":{"WaterBillYenTest":"water_bill_yen の計算結果と拒否する入力を試験する"}}

    # 試験名: 使用量と区分の単価を掛け、基本料金を足して返す
    def test_multiplies_unit_price_and_adds_basic(self):
        # 一般は 1500 + 180 × 10 = 3300 円
        self.assertEqual(water_bill_yen(10, "一般"), 3300)
        # 多量は 2000 + 220 × 10 = 4200 円
        self.assertEqual(water_bill_yen(10, "多量"), 4200)

    # 使用量が 0 なら基本料金だけになる
    def test_zero_usage_gives_basic_only(self):
        self.assertEqual(water_bill_yen(0, "一般"), 1500)

    # 同じ使用量でも、多量の区分は一般より高くなる
    def test_large_tier_costs_more_than_standard(self):
        self.assertGreater(water_bill_yen(20, "多量"), water_bill_yen(20, "一般"))

    # 料金表に無い区分、または文字列でない区分は拒否する
    def test_rejects_unknown_or_non_string_tier(self):
        for bad in ("少量", "", None, 1):
            with self.assertRaises(ValueError):
                water_bill_yen(10, bad)

    # 使用量が負の数、整数でない、または bool の時は拒否する
    def test_rejects_bad_usage(self):
        for bad in (-1, 10.5, True, "10"):
            with self.assertRaises(ValueError):
                water_bill_yen(bad, "一般")
