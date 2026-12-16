# parcel_count（U4725）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"荷物の大きさ別の個数集計と拒否する入力を試験する"}}
import unittest

from parcel_count import parcel_totals


class ParcelCountTest(unittest.TestCase):
    # {"責務":{"ParcelCountTest":"parcel_totals の集計結果と拒否する入力を試験する"}}

    # 試験名: 荷物の大きさごとに個数を合計し、大きさ別の一覧を返す
    def test_sums_counts_per_size_in_name_order(self):
        # 「中」は二回に分かれていても合計し、一覧は名前順に並ぶ
        parcels = [("中", 2), ("小", 5), ("中", 3), ("大", 0)]
        self.assertEqual(parcel_totals(parcels), {"大": 0, "小": 5, "中": 5})

    # 空の一覧、形の違う行、負の個数、整数でない個数は拒否する
    def test_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            parcel_totals([])
        with self.assertRaises(ValueError):
            parcel_totals([("小",)])
        with self.assertRaises(ValueError):
            parcel_totals([("小", -1)])
        with self.assertRaises(ValueError):
            parcel_totals([("小", 1.5)])
        with self.assertRaises(ValueError):
            parcel_totals([("小", True)])

    # 大きさが空の文字列や文字列でない時は拒否する
    def test_rejects_invalid_size(self):
        with self.assertRaises(ValueError):
            parcel_totals([("", 1)])
        with self.assertRaises(ValueError):
            parcel_totals([(3, 1)])
