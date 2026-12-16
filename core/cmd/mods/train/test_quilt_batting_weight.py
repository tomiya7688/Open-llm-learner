# quilt_batting_weight（U4823）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"綿の重さの計算、丸め、不正な寸法と密度の拒否を試験する"}}
import unittest

from quilt_batting_weight import quilt_batting_weight


class QuiltBattingWeightTest(unittest.TestCase):
    # {"責務":{"QuiltBattingWeightTest":"quilt_batting_weight の計算結果と拒否する入力を試験する"}}

    # 面積（平方メートル）に密度を掛け、キログラムに直す
    def test_computes_weight_in_kilograms(self):
        # 100 cm 四方は 1 平方メートル。密度 300 グラムなら 0.3 キログラム
        self.assertEqual(quilt_batting_weight(100, 100, 300), 0.3)

    # 結果は小数第二位に丸める
    def test_rounds_to_two_decimals(self):
        # 面積 0.5 平方メートル、密度 1000 なら 0.5 キログラム
        self.assertEqual(quilt_batting_weight(100, 50, 1000), 0.5)
        # 0.0333... キログラムは 0.03 に丸める
        self.assertEqual(quilt_batting_weight(100, 100, 33.333), 0.03)

    # 寸法が 0 以下なら拒否する
    def test_rejects_non_positive_dimensions(self):
        with self.assertRaises(ValueError):
            quilt_batting_weight(0, 100, 300)
        with self.assertRaises(ValueError):
            quilt_batting_weight(100, -1, 300)

    # 密度が負なら拒否し、0 は綿なしとして 0 を返す
    def test_rejects_negative_density(self):
        with self.assertRaises(ValueError):
            quilt_batting_weight(100, 100, -1)
        self.assertEqual(quilt_batting_weight(100, 100, 0), 0.0)


if __name__ == "__main__":
    unittest.main()
