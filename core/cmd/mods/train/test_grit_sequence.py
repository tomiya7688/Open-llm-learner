# grit_sequence（U4801）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"研磨の番手の並びと、拒否する入力を試験する"}}
import unittest

from grit_sequence import grit_sequence


class GritSequenceTest(unittest.TestCase):
    # {"責務":{"GritSequenceTest":"grit_sequence の並びと拒否する入力を試験する"}}

    # 試験名: 始めから仕上がりまでの番手を粗い順に並べる
    def test_returns_grits_from_coarse_to_fine(self):
        # 180 から 600 までは、180・220・240・280・320・360・400・500・600 の順になる
        self.assertEqual(
            grit_sequence(180, 600),
            [180, 220, 240, 280, 320, 360, 400, 500, 600],
        )

    # 試験名: 始めと仕上がりが同じなら、その番手だけを返す
    def test_same_start_and_finish_returns_single_grit(self):
        self.assertEqual(grit_sequence(400, 400), [400])

    # 試験名: 仕上がりが始めより粗い時は拒否する
    def test_rejects_finish_coarser_than_start(self):
        # 400 から 240 へは、細かくする向きではないので拒否する
        with self.assertRaises(ValueError):
            grit_sequence(400, 240)

    # 試験名: 範囲（80〜3000）の外の番手は拒否する
    def test_rejects_grit_out_of_range(self):
        # 60 は範囲の下限より小さい
        with self.assertRaises(ValueError):
            grit_sequence(60, 400)
        # 3500 は範囲の上限より大きい
        with self.assertRaises(ValueError):
            grit_sequence(80, 3500)

    # 試験名: 整数でない番手や標準の並びに無い番手は拒否する
    def test_rejects_non_integer_and_non_standard_grit(self):
        # 文字列は番手として扱わない
        with self.assertRaises(ValueError):
            grit_sequence("180", 400)
        # bool は整数だが番手ではない
        with self.assertRaises(ValueError):
            grit_sequence(True, 400)
        # 範囲内でも標準の並びに無い番手は拒否する
        with self.assertRaises(ValueError):
            grit_sequence(90, 400)


if __name__ == "__main__":
    unittest.main()
