# parking_slots（U5313）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"駐車場の必要台数の計算、拒否する入力、表示の形を試験する"}}
import unittest

from parking_slots import parking_label, parking_slots


class ParkingSlotsTest(unittest.TestCase):
    # {"責務":{"ParkingSlotsTest":"parking_slots の計算結果と拒否する入力を試験する"}}

    # 試験名: 来客数 × 滞在時間 ÷ 60 × 1.2 を切り上げた台数になる
    def test_typical_values(self):
        # 10 台 × 60 分 ÷ 60 × 1.2 = 12 台（ちょうど）
        self.assertEqual(parking_slots(10, 60), 12)
        # 3 台 × 30 分 ÷ 60 × 1.2 = 1.8 → 2 台
        self.assertEqual(parking_slots(3, 30), 2)
        # 1 台 × 480 分 ÷ 60 × 1.2 = 9.6 → 10 台
        self.assertEqual(parking_slots(1, 480), 10)

    # 試験名: 来客 0 または滞在 0 の時は 0 台になる
    def test_zero_gives_zero_slots(self):
        self.assertEqual(parking_slots(0, 100), 0)
        self.assertEqual(parking_slots(5, 0), 0)

    # 試験名: 負の来客数、滞在時間が 0〜480 分の外、整数でない値は ValueError
    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            parking_slots(-1, 60)
        with self.assertRaises(ValueError):
            parking_slots(3, -1)
        with self.assertRaises(ValueError):
            parking_slots(3, 481)
        with self.assertRaises(ValueError):
            parking_slots(3, 30.5)
        with self.assertRaises(ValueError):
            parking_slots(True, 30)

    # 試験名: 結果は整数で、表示は「N台」の形になる
    def test_result_is_int_and_label_shows_cars(self):
        slots = parking_slots(10, 60)
        self.assertIsInstance(slots, int)
        self.assertEqual(parking_label(slots), "12台")
        with self.assertRaises(ValueError):
            parking_label(-3)
