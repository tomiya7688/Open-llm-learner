#!/usr/bin/env python3
# 布の必要量の試験: 幅に合わせた幅方向の枚数と長さ、部品が入らない場合と不正な入力の例外。
# {"責務":{"FabricCutTest":"fabric_needed が幅に合わせて切り取る枚数と長さを返し、不正な入力で例外にすることを確かめる"},
#  "処理":["幅方向の枚数と長さを確かめる","枚数 0 と端の寸法を確かめる","部品が幅に入らない・不正な入力で例外になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{}}

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fabric_cut  # noqa: E402


class FabricCutTest(unittest.TestCase):
    # {"責務":{"FabricCutTest":"布の必要量の試験をまとめる"},"処理":["長さと枚数の試験を実行する"],"引数":{},"戻り値":{},"副作用":{}}

    def test_length_and_per_row(self):
        # {"責務":{"test_length_and_per_row":"幅に合わせて切り取る枚数と長さを返す"},"処理":["幅方向の枚数と段数から長さを確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        # 幅 150 に幅 40 の部品は 3 枚並ぶ。5 枚なら 2 段で、高さ 30 から長さ 60
        self.assertEqual(
            fabric_cut.fabric_needed(150, 40, 30, 5),
            {"length": 60, "per_row": 3},
        )
        # 3 枚ちょうどなら 1 段
        self.assertEqual(
            fabric_cut.fabric_needed(120, 40, 30, 3),
            {"length": 30, "per_row": 3},
        )
        # 枚数 0 なら長さ 0
        self.assertEqual(
            fabric_cut.fabric_needed(120, 40, 30, 0),
            {"length": 0, "per_row": 3},
        )

    def test_piece_wider_than_fabric_raises(self):
        # {"責務":{"test_piece_wider_than_fabric_raises":"部品が布の幅に入らなければ例外にする"},"処理":["幅を超える部品で ValueError を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        with self.assertRaises(ValueError):
            fabric_cut.fabric_needed(30, 40, 30, 1)

    def test_invalid_input_raises(self):
        # {"責務":{"test_invalid_input_raises":"不正な入力で ValueError になる"},"処理":["0 以下の寸法・負の枚数・小数・bool を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        with self.assertRaises(ValueError):
            fabric_cut.fabric_needed(0, 1, 1, 1)
        with self.assertRaises(ValueError):
            fabric_cut.fabric_needed(100, 10, 10, -1)
        with self.assertRaises(ValueError):
            fabric_cut.fabric_needed(100.0, 10, 10, 1)
        with self.assertRaises(ValueError):
            fabric_cut.fabric_needed(100, True, 10, 1)


if __name__ == "__main__":
    unittest.main()
