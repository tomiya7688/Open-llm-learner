"""scale_lr_by_batch の試験。正常系、境界値、TypeError、ValueError を確かめる。"""

import math
import unittest

from lr_scale_by_batch import scale_lr_by_batch


# {"責務": "scale_lr_by_batch の正常系・境界・例外を検査する", "処理": "代表的な入力で戻り値を比べ、不正な型と値で例外が出ることを確かめる", "引数": "なし（unittest が起動する）", "戻り値": "なし", "エラー": "期待と違えば unittest の失敗として報告する", "補足": "入力は各試験の中で作るため、試験同士は独立している"}
class ScaleLrByBatchTest(unittest.TestCase):

    # 同じバッチなら学習率は変わらない
    def test_same_batch_keeps_lr(self):
        self.assertEqual(scale_lr_by_batch(0.001, 32, 32), 0.001)

    # バッチが 2 倍なら学習率も 2 倍になる
    def test_double_batch_doubles_lr(self):
        self.assertAlmostEqual(scale_lr_by_batch(0.001, 32, 64), 0.002)

    # バッチが半分なら学習率も半分になる
    def test_half_batch_halves_lr(self):
        self.assertAlmostEqual(scale_lr_by_batch(0.1, 64, 32), 0.05)

    # 戻り値は常に float になる
    def test_returns_float(self):
        result = scale_lr_by_batch(1, 4, 8)
        self.assertIsInstance(result, float)
        self.assertEqual(result, 2.0)

    # 最小のバッチ 1 同士でも計算できる
    def test_minimum_batch_one(self):
        self.assertAlmostEqual(scale_lr_by_batch(0.5, 1, 1), 0.5)

    # 非常に小さい学習率でも比例計算が成り立つ
    def test_very_small_lr(self):
        self.assertAlmostEqual(scale_lr_by_batch(1e-12, 2, 6), 3e-12)

    # 基準バッチより大幅に大きくても比例する
    def test_large_ratio(self):
        self.assertAlmostEqual(scale_lr_by_batch(0.0001, 1, 1000), 0.1)

    # 整数の学習率も受け付けて float で返す
    def test_int_lr_accepted(self):
        result = scale_lr_by_batch(2, 10, 5)
        self.assertIsInstance(result, float)
        self.assertEqual(result, 1.0)

    # 学習率が文字列なら TypeError
    def test_lr_wrong_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            scale_lr_by_batch("0.1", 32, 64)

    # バッチが float なら TypeError
    def test_batch_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            scale_lr_by_batch(0.1, 32.0, 64)
        with self.assertRaises(TypeError):
            scale_lr_by_batch(0.1, 32, 64.0)

    # bool は数値として扱わず TypeError
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            scale_lr_by_batch(True, 32, 64)
        with self.assertRaises(TypeError):
            scale_lr_by_batch(0.1, True, 64)

    # 学習率が 0 なら ValueError
    def test_zero_lr_raises_value_error(self):
        with self.assertRaises(ValueError):
            scale_lr_by_batch(0.0, 32, 64)

    # 学習率が負なら ValueError
    def test_negative_lr_raises_value_error(self):
        with self.assertRaises(ValueError):
            scale_lr_by_batch(-0.1, 32, 64)

    # NaN と無限大の学習率は ValueError
    def test_non_finite_lr_raises_value_error(self):
        for value in (math.nan, math.inf, -math.inf):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    scale_lr_by_batch(value, 32, 64)

    # 基準バッチが 0 以下なら ValueError
    def test_base_batch_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            scale_lr_by_batch(0.1, 0, 64)
        with self.assertRaises(ValueError):
            scale_lr_by_batch(0.1, -4, 64)

    # 新しいバッチが 0 以下なら ValueError
    def test_new_batch_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            scale_lr_by_batch(0.1, 32, 0)
        with self.assertRaises(ValueError):
            scale_lr_by_batch(0.1, 32, -1)

    # 入力を変更しないことを確かめる（整数は値が変わらない）
    def test_inputs_unchanged(self):
        base_lr, base_batch, new_batch = 0.01, 16, 48
        scale_lr_by_batch(base_lr, base_batch, new_batch)
        self.assertEqual((base_lr, base_batch, new_batch), (0.01, 16, 48))


if __name__ == "__main__":
    unittest.main()
