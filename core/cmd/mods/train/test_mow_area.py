# mow_area（U4511）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"草刈りの面積の計算と拒否する入力を試験する"}}
import math
import unittest

from mow_area import mow_area_m2


class MowAreaTest(unittest.TestCase):
    # {"責務":{"MowAreaTest":"mow_area_m2 の計算結果と拒否する入力を試験する"}}

    # 試験名: 四角形の辺の長さから面積を求める
    def test_rectangle_area_from_sides(self):
        # 縦 4 m、横 2.5 m の面積は 10 平方メートル
        self.assertAlmostEqual(mow_area_m2(width_m=2.5, height_m=4), 10.0)

    # 試験名: 円の半径から面積を求める
    def test_circle_area_from_radius(self):
        # 半径 2 m の円の面積は 4 π 平方メートル
        self.assertAlmostEqual(mow_area_m2(radius_m=2), 4 * math.pi)

    # 形の指定が無い時は拒否する
    def test_rejects_no_shape(self):
        with self.assertRaises(ValueError):
            mow_area_m2()

    # 四角形と円の両方を指定した時は拒否する
    def test_rejects_both_shapes(self):
        with self.assertRaises(ValueError):
            mow_area_m2(width_m=1, height_m=1, radius_m=1)

    # 四角形の辺が片方だけの時は拒否する
    def test_rejects_only_one_side(self):
        with self.assertRaises(ValueError):
            mow_area_m2(width_m=3)

    # 零以下、非数、bool、有限でない値は拒否する
    def test_rejects_bad_lengths(self):
        for bad in (0, -1, "2", True, float("nan"), float("inf")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    mow_area_m2(radius_m=bad)
