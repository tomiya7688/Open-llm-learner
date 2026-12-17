# slab_concrete_m3（U5503）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"コンクリートの必要量を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from slab_concrete_m3 import slab_concrete_m3


class SlabConcreteM3Test(unittest.TestCase):
    # {"責務":{"SlabConcreteM3Test":"slab_concrete_m3 の計算結果と拒否する入力を試験する"}}

    # 試験名: 縦 × 横 × 厚さ × 1.05 を代表的な値で確かめる
    def test_typical_values(self):
        # 2 m × 3 m × 0.1 m は 0.6 m³。× 1.05 は 0.63 m³
        self.assertEqual(slab_concrete_m3(2, 3, 0.1), 0.63)
        # 4 m × 5 m × 0.2 m は 4.0 m³。× 1.05 は 4.2 m³
        self.assertEqual(slab_concrete_m3(4, 5, 0.2), 4.2)

    # 試験名: 小数第二位に切り上げる（小数第三位が 0 でなければ上へ）
    def test_round_up_to_two_decimals(self):
        # 1 m × 1 m × 0.1 m は 0.1 m³。× 1.05 は 0.105 m³。切り上げて 0.11
        self.assertEqual(slab_concrete_m3(1, 1, 0.1), 0.11)
        # 1 m × 1 m × 1 m は 1.05 m³。切り上げても 1.05 のまま
        self.assertEqual(slab_concrete_m3(1, 1, 1), 1.05)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_negative_and_out_of_range(self):
        with self.assertRaises(ValueError):
            slab_concrete_m3(-2, 3, 0.1)
        with self.assertRaises(ValueError):
            slab_concrete_m3(2, 0.09, 0.1)
        with self.assertRaises(ValueError):
            slab_concrete_m3(2, 3, 20.1)
        with self.assertRaises(ValueError):
            slab_concrete_m3(2, 3, 0)

    # 試験名: 数値でない・有限でない入力は ValueError
    def test_rejects_non_numeric_and_non_finite(self):
        with self.assertRaises(ValueError):
            slab_concrete_m3(True, 3, 0.1)
        with self.assertRaises(ValueError):
            slab_concrete_m3(2, "3", 0.1)
        with self.assertRaises(ValueError):
            slab_concrete_m3(2, 3, float("inf"))

    # 試験名: 結果は小数第二位までの float で、単位は立方メートル
    def test_result_type_and_display(self):
        result = slab_concrete_m3(2, 3, 0.1)
        self.assertIsInstance(result, float)
        self.assertEqual(repr(result), "0.63")
        self.assertEqual(round(result, 2), result)


if __name__ == "__main__":
    unittest.main()
