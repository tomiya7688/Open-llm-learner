# floor_boards（U4506）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"床の板の枚数計算、余裕の割合の扱い、不正な入力の拒否を試験する"}}
import unittest

from floor_boards import boards_needed


class BoardsNeededTest(unittest.TestCase):
    # {"責務":{"BoardsNeededTest":"boards_needed の枚数計算と拒否する入力を試験する"}}

    # 試験名: 余裕の割合を足してから枚数を切り上げる
    def test_margin_is_added_before_rounding_up(self):
        # 部屋の面積 10 x 10 = 100、板の面積 10 x 10 = 100 なので、そのままなら 1 枚
        self.assertEqual(boards_needed(10, 10, 10, 10, 0), 1)
        # 五割の余裕を足すと 150 / 100 = 1.5 になり、切り上げて 2 枚
        self.assertEqual(boards_needed(10, 10, 10, 10, 0.5), 2)

    # 余裕の割合の既定は 0 で、余裕を足さない
    def test_default_margin_is_zero(self):
        self.assertEqual(boards_needed(10, 10, 10, 10), 1)

    # 小数の寸法でも誤差なく切り上げられる
    def test_decimal_dimensions_are_exact(self):
        # 3.0 x 2.0 = 6.0 の部屋を、0.5 x 2.0 = 1.0 の板で敷く（余裕なし）
        self.assertEqual(boards_needed(3.0, 2.0, 0.5, 2.0), 6)

    # 0 以下の寸法は拒否する
    def test_rejects_non_positive_dimension(self):
        with self.assertRaises(ValueError):
            boards_needed(0, 10, 10, 10)
        with self.assertRaises(ValueError):
            boards_needed(10, -1, 10, 10)

    # 負の余裕の割合は拒否する
    def test_rejects_negative_margin(self):
        with self.assertRaises(ValueError):
            boards_needed(10, 10, 10, 10, -0.1)

    # 数値でない値や bool は拒否する
    def test_rejects_non_numeric_input(self):
        with self.assertRaises(ValueError):
            boards_needed("10", 10, 10, 10)
        with self.assertRaises(ValueError):
            boards_needed(True, 10, 10, 10)


if __name__ == "__main__":
    unittest.main()
