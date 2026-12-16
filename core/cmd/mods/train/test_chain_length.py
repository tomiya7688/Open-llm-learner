# chain_length（U5024）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"チェーンのリンク数の目安を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from chain_length import chain_length


class ChainLengthTest(unittest.TestCase):
    # {"責務":{"ChainLengthTest":"chain_length の計算結果、偶数への切り上げ、単位と表示の形、拒否する入力を試験する"}}

    # 試験名: 歯数の和の半分に軸間の係数を足して求める計算を代表的な値で確かめる
    def test_formula_with_typical_values(self):
        # 前 42 歯、後 16 歯、直径 622 mm: 29 + 622 / 12.7 = 29 + 48.976… = 77.976… を切り上げて 78（偶数）
        self.assertEqual(chain_length(42, 16, 622), 78)
        # 前 50 歯、後 11 歯、直径 508 mm: 30.5 + 40 = 70.5 を切り上げて 71、偶数にして 72
        self.assertEqual(chain_length(50, 11, 508), 72)

    # 試験名: 結果は偶数に切り上げて返す
    def test_result_is_even(self):
        for front, rear, diameter in [(40, 20, 600), (36, 18, 550), (52, 12, 700)]:
            self.assertEqual(chain_length(front, rear, diameter) % 2, 0)

    # 試験名: 負の値、0 以下、範囲外の入力は ValueError にする
    def test_rejects_negative_or_out_of_range(self):
        with self.assertRaises(ValueError):
            chain_length(0, 16, 622)
        with self.assertRaises(ValueError):
            chain_length(42, -1, 622)
        with self.assertRaises(ValueError):
            chain_length(42, 16, 0)
        with self.assertRaises(ValueError):
            chain_length(42, 16, -622)

    # 試験名: 整数でない歯数、数値でない直径、有限でない直径は ValueError にする
    def test_rejects_non_numeric_or_non_finite(self):
        with self.assertRaises(ValueError):
            chain_length(42.5, 16, 622)
        with self.assertRaises(ValueError):
            chain_length(True, 16, 622)
        with self.assertRaises(ValueError):
            chain_length(42, 16, "622")
        with self.assertRaises(ValueError):
            chain_length(42, 16, float("inf"))

    # 試験名: 結果は整数（リンク）で返す
    def test_result_is_integer_links(self):
        self.assertIsInstance(chain_length(42, 16, 622), int)


if __name__ == "__main__":
    unittest.main()
