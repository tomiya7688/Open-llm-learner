# shift_staff_count（U5312）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"必要な人数の計算、拒否する入力、表示の形を試験する"}}
import unittest

from shift_staff_count import shift_staff_count, shift_staff_label


class ShiftStaffCountTest(unittest.TestCase):
    # {"責務":{"ShiftStaffCountTest":"shift_staff_count の計算結果と拒否する入力を試験する"}}

    # 試験名: 客数を受け持ち数で割り、切り上げた人数になる
    def test_ceiling_division(self):
        # 10 ÷ 3 = 3.33… → 4、9 ÷ 3 = 3 はちょうど割り切れる
        self.assertEqual(shift_staff_count(10, 3), 4)
        self.assertEqual(shift_staff_count(9, 3), 3)
        self.assertEqual(shift_staff_count(1, 5), 1)

    # 試験名: 客数 0 の時は 0 人になる
    def test_zero_customers_needs_no_staff(self):
        self.assertEqual(shift_staff_count(0, 4), 0)

    # 試験名: 負の値、整数でない値、受け持ち数が 0 以下の時は ValueError
    def test_rejects_negative_and_out_of_range(self):
        with self.assertRaises(ValueError):
            shift_staff_count(-1, 3)
        with self.assertRaises(ValueError):
            shift_staff_count(5, 0)
        with self.assertRaises(ValueError):
            shift_staff_count(5, -2)
        with self.assertRaises(ValueError):
            shift_staff_count(2.5, 3)
        with self.assertRaises(ValueError):
            shift_staff_count(True, 3)

    # 試験名: 結果は整数で、表示は「N人」の形になる。負の人数は ValueError
    def test_result_is_int_and_label_shows_people(self):
        staff = shift_staff_count(10, 3)
        self.assertIsInstance(staff, int)
        self.assertEqual(shift_staff_label(staff), "4人")
        with self.assertRaises(ValueError):
            shift_staff_label(-1)
