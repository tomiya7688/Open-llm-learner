"""uv_burn_time の試験（U4621）。試験名: 肌の型の基準時間を紫外線の指数で割る。"""
import unittest

from uv_burn_time import minutes_to_burn

# 試験用の基準時間の表（値は試験のための仮の数で、設計の値ではない）
TABLE = {1: 10.0, 2: 15.0, 3: 20.0, 4: 30.0, 5: 40.0, 6: 60.0}


class TestUvBurnTime(unittest.TestCase):
    # 肌の型の基準時間を紫外線の指数で割る
    def test_base_time_divided_by_index(self):
        self.assertEqual(minutes_to_burn(1, 2.0, TABLE), 5.0)
        self.assertEqual(minutes_to_burn(6, 4, TABLE), 15.0)

    def test_each_skin_type_uses_its_own_base(self):
        for skin_type in range(1, 7):
            self.assertEqual(minutes_to_burn(skin_type, 1, TABLE), TABLE[skin_type])

    def test_zero_or_negative_index_rejected(self):
        with self.assertRaises(ValueError):
            minutes_to_burn(3, 0, TABLE)
        with self.assertRaises(ValueError):
            minutes_to_burn(3, -1, TABLE)

    def test_skin_type_out_of_range_rejected(self):
        for bad in (0, 7, -1):
            with self.assertRaises(ValueError):
                minutes_to_burn(bad, 1, TABLE)

    def test_skin_type_must_be_int(self):
        with self.assertRaises(ValueError):
            minutes_to_burn(2.0, 1, TABLE)
        with self.assertRaises(ValueError):
            minutes_to_burn(True, 1, TABLE)

    def test_index_must_be_finite_number(self):
        with self.assertRaises(ValueError):
            minutes_to_burn(1, float("nan"), TABLE)
        with self.assertRaises(ValueError):
            minutes_to_burn(1, "3", TABLE)

    def test_table_must_have_all_skin_types(self):
        partial = {k: v for k, v in TABLE.items() if k != 4}
        with self.assertRaises(ValueError):
            minutes_to_burn(1, 1, partial)
        with self.assertRaises(ValueError):
            minutes_to_burn(1, 1, [10.0])


if __name__ == "__main__":
    unittest.main()
