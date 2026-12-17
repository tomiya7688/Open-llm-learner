# neo_lr_scale の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"バッチ件数に比例した学習率、同じ件数での恒等、不正な値の拒否を試験する"}}
import unittest

from neo_lr_scale import scale_lr


class ScaleLrTest(unittest.TestCase):
    # {"責務":{"ScaleLrTest":"scale_lr の線形スケーリングと、拒否する入力を試験する"}}

    # 試験名: バッチ件数の比に比例して学習率が増える
    def test_linear_scaling(self):
        # 32 件から 64 件へ倍にすると、学習率も 2 倍になる
        self.assertAlmostEqual(scale_lr(0.001, 32, 64), 0.002)
        # 件数を半分にすると、学習率も半分になる
        self.assertAlmostEqual(scale_lr(0.001, 32, 16), 0.0005)

    # 試験名: 件数が基準と同じなら学習率はそのまま
    def test_same_batch_keeps_lr(self):
        # 基準と現在が同じ 8 件なら、0.01 のまま
        self.assertAlmostEqual(scale_lr(0.01, 8, 8), 0.01)

    # 試験名: 学習率が 0 以下・非有限、件数が 1 未満は ValueError にする
    def test_rejects_out_of_range(self):
        # 学習率は 0 より大きい有限な数だけ
        for bad_lr in (0.0, -0.1, float("nan")):
            with self.assertRaises(ValueError):
                scale_lr(bad_lr, 32, 64)
        # 件数は 1 以上が必要
        with self.assertRaises(ValueError):
            scale_lr(0.001, 0, 64)

    # 試験名: 型が違う値と bool は TypeError にする
    def test_rejects_wrong_type(self):
        # bool は件数としても学習率としても使わない
        with self.assertRaises(TypeError):
            scale_lr(0.001, 32, True)
        with self.assertRaises(TypeError):
            scale_lr(True, 32, 64)


if __name__ == "__main__":
    unittest.main()
