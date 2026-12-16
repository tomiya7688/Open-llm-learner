# tatami_count（U4817）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"畳の枚数の計算、切り上げ、拒否する入力を試験する"}}
import unittest

from tatami_count import tatami_count


class TatamiCountTest(unittest.TestCase):
    # {"責務":{"TatamiCountTest":"tatami_count の計算結果と拒否する入力を試験する"}}

    # 試験名: 面積が割り切れる時はその枚数を返す
    def test_exact_division_returns_count(self):
        # 360 × 360 の部屋は 129600、90 × 180 の畳は 16200 なので 8 枚
        self.assertEqual(tatami_count(360, 360, 90, 180), 8)

    # 試験名: 面積が割り切れない時は切り上げる
    def test_rounds_up_partial_tatami(self):
        # 361 × 360 は 129960 で、畳 8 枚では足りないので 9 枚
        self.assertEqual(tatami_count(361, 360, 90, 180), 9)

    # 試験名: 同じ広さなら寸法の組み方が違っても同じ枚数を返す
    def test_same_area_gives_same_count(self):
        square = tatami_count(360, 360, 90, 180)
        long_room = tatami_count(720, 180, 90, 180)
        self.assertEqual(square, long_room)

    # 試験名: 寸法が 0 以下、または数値でない時は拒否する
    def test_rejects_non_positive_or_invalid_dimensions(self):
        with self.assertRaises(ValueError):
            tatami_count(0, 360, 90, 180)
        with self.assertRaises(ValueError):
            tatami_count(360, -1, 90, 180)
        with self.assertRaises(ValueError):
            tatami_count(360, 360, 90, "180")
