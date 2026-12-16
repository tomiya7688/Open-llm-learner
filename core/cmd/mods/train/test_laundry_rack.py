# laundry_rack（U4522）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"物干しの本数の計算と、不正な入力の拒否を試験する"}}
import unittest

from laundry_rack import racks_needed


class RacksNeededTest(unittest.TestCase):
    # {"責務":{"RacksNeededTest":"racks_needed の計算結果と拒否する入力を試験する"}}

    # 試験名: 数を一本の数で割り、切り上げる
    def test_divides_and_rounds_up(self):
        # 7 枚を一本に 3 枚ずつ干すと、3 本必要
        self.assertEqual(racks_needed(7, 3), 3)
        # 割り切れる時は切り上げずにその数
        self.assertEqual(racks_needed(6, 3), 2)

    # 干す物が 0 の時は 0 本
    def test_zero_items_needs_no_rack(self):
        self.assertEqual(racks_needed(0, 3), 0)

    # 一本に掛けられる数が 0 以下なら拒否する
    def test_non_positive_per_rack_is_rejected(self):
        with self.assertRaises(ValueError):
            racks_needed(5, 0)
        with self.assertRaises(ValueError):
            racks_needed(5, -2)

    # 整数でない値は拒否する
    def test_non_integer_is_rejected(self):
        with self.assertRaises(ValueError):
            racks_needed(2.5, 3)
        with self.assertRaises(ValueError):
            racks_needed(4, "3")


if __name__ == "__main__":
    unittest.main()
