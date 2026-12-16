#!/usr/bin/env python3
# 旅程の移動距離の合計（U4419）の試験。区間の合計、区間が無い時の 0、負の距離の拒否を確かめる。
# {"責務":{"TripLegsTest":"距離の合計と入力の検査を確かめる"},
#  "処理":["区間が無い時は 0 を返す","区間の距離を合計する","負の距離を ValueError にする"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trip_legs  # noqa: E402


class TripLegsTest(unittest.TestCase):
    # {"責務":{"test_区間が無い時は0を返す":"空の一覧の合計が 0 になることを確かめる"},
    #  "処理":["空の一覧を渡し、合計 0 を確かめる"],
    #  "引数":{"self":"unittest のテストケース"},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_区間が無い時は0を返す(self):
        self.assertEqual(trip_legs.total_distance([]), 0)

    # {"責務":{"test_区間の距離を合計する":"小数を含む区間の合計を確かめる"},
    #  "処理":["1.5 と 2.25 の合計 3.75 を確かめる"],
    #  "引数":{"self":"unittest のテストケース"},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_区間の距離を合計する(self):
        self.assertEqual(trip_legs.total_distance([1.5, 2.25]), 3.75)

    # {"責務":{"test_負の距離を拒否する":"負の距離と数でない値が ValueError になることを確かめる"},
    #  "処理":["負の距離と文字列を渡し、ValueError を確かめる"],
    #  "引数":{"self":"unittest のテストケース"},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_負の距離を拒否する(self):
        with self.assertRaises(ValueError):
            trip_legs.total_distance([10, -1])
        with self.assertRaises(ValueError):
            trip_legs.total_distance(["10"])


if __name__ == "__main__":
    unittest.main()
