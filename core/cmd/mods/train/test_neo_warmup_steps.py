# neo_warmup_steps の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"全歩数に割合を掛けた切り捨て、端の値、不正な値の拒否を試験する"}}
import unittest

from neo_warmup_steps import warmup_steps


class WarmupStepsTest(unittest.TestCase):
    # {"責務":{"WarmupStepsTest":"warmup_steps の切り捨てと端の値、拒否する入力を試験する"}}

    # 試験名: 全歩数に割合を掛けて切り捨てる
    def test_floor_of_product(self):
        # 100 × 0.1 は 10 歩
        self.assertEqual(warmup_steps(100, 0.1), 10)
        # 10 × 0.29 は 2.9 なので 2 歩
        self.assertEqual(warmup_steps(10, 0.29), 2)

    # 試験名: 十進数の割合でも浮動小数の誤差で 1 歩減らない
    def test_decimal_ratio_not_reduced_by_float_error(self):
        # 0.29 × 100 は 29 歩（二進の誤差で 28 にならない）
        self.assertEqual(warmup_steps(100, 0.29), 29)

    # 試験名: 割合 0 は 0 歩、割合 1 は全歩数を返す
    def test_ratio_edges(self):
        # 割合 0 は準備なし
        self.assertEqual(warmup_steps(50, 0), 0)
        # 割合 1 は全歩数と同じ
        self.assertEqual(warmup_steps(50, 1), 50)

    # 試験名: 全歩数が 1 未満、割合が範囲外・非有限は拒否する
    def test_rejects_out_of_range(self):
        # 全歩数は 1 以上が必要
        with self.assertRaises(ValueError):
            warmup_steps(0, 0.1)
        # 割合は 0 から 1 の範囲の有限な数だけ
        with self.assertRaises(ValueError):
            warmup_steps(100, 1.5)
        with self.assertRaises(ValueError):
            warmup_steps(100, float("nan"))

    # 試験名: 整数でない全歩数と bool は TypeError にする
    def test_rejects_wrong_type(self):
        # float の全歩数は受け付けない
        with self.assertRaises(TypeError):
            warmup_steps(100.0, 0.1)
        # bool は割合としても扱わない
        with self.assertRaises(TypeError):
            warmup_steps(100, True)


if __name__ == "__main__":
    unittest.main()
