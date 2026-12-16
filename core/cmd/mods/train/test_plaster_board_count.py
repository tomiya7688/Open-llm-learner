# plaster_board_count（U5007）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"石膏ボードの必要枚数を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from plaster_board_count import plaster_board_count


class PlasterBoardCountTest(unittest.TestCase):
    # {"責務":{"PlasterBoardCountTest":"plaster_board_count の計算結果、単位と表示の形、拒否する入力を試験する"}}

    # 試験名: 面積を板一枚の面積で割り、端材の割合を足して切り上げる計算を確かめる
    def test_formula_with_waste(self):
        # 壁 20 m2、天井 10 m2、板 1.8 m2 なら 30 / 1.8 = 16.67、端材 0.1 を足して 16.77 → 17 枚
        self.assertEqual(plaster_board_count(20, 10, 1.8)["枚数"], 17)

    # 試験名: 端材の割合が 0 なら面積の商だけを切り上げる
    def test_zero_waste(self):
        # 30 / 1.5 = 20.0 ちょうどは切り上げても 20 枚
        self.assertEqual(plaster_board_count(20, 10, 1.5, waste_ratio=0)["枚数"], 20)
        # 31 / 1.5 = 20.67 は 21 枚
        self.assertEqual(plaster_board_count(21, 10, 1.5, waste_ratio=0)["枚数"], 21)

    # 試験名: 面積の合計が 0 の時は 0 枚を返す
    def test_zero_area_returns_zero(self):
        self.assertEqual(plaster_board_count(0, 0, 1.8), {"枚数": 0})

    # 試験名: 結果の単位（枚）と表示の形（枚数のキー、整数）を確かめる
    def test_output_shape_and_unit(self):
        result = plaster_board_count(20, 10, 1.8)
        self.assertEqual(set(result.keys()), {"枚数"})
        self.assertIsInstance(result["枚数"], int)

    # 試験名: 板の面積が 0 以下の時は ValueError にする
    def test_rejects_non_positive_board_area(self):
        with self.assertRaises(ValueError):
            plaster_board_count(20, 10, 0)
        with self.assertRaises(ValueError):
            plaster_board_count(20, 10, -1.8)

    # 試験名: 負の面積・負の端材の割合や数値でない入力は ValueError にする
    def test_rejects_negative_or_non_numeric(self):
        with self.assertRaises(ValueError):
            plaster_board_count(-1, 10, 1.8)
        with self.assertRaises(ValueError):
            plaster_board_count(20, 10, 1.8, waste_ratio=-0.1)
        with self.assertRaises(ValueError):
            plaster_board_count("20", 10, 1.8)
        with self.assertRaises(ValueError):
            plaster_board_count(20, float("nan"), 1.8)


if __name__ == "__main__":
    unittest.main()
