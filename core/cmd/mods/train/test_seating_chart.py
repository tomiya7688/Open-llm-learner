# seating_chart（U5222）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"卓ごとの人数の割り振り、拒否する入力、結果の形を試験する"}}
import unittest

from seating_chart import seating_chart


class SeatingChartTest(unittest.TestCase):
    # {"責務":{"SeatingChartTest":"seating_chart の割り振りと拒否する入力を試験する"}}

    # 試験名: 卓の数を切り上げ、人数を卓に差が一人以内になるよう割り振る
    def test_distributes_people_evenly_across_tables(self):
        # 10 人を定員 4 で割ると卓は 3 つ。4・3・3 と割り振る
        self.assertEqual(seating_chart(10, 4), [4, 3, 3])
        # 8 人を定員 4 なら卓は 2 つで、ちょうど 4 人ずつ
        self.assertEqual(seating_chart(8, 4), [4, 4])
        # 1 人だけなら卓は 1 つ
        self.assertEqual(seating_chart(1, 6), [1])

    # 試験名: 割り振った人数の合計は入力の人数と一致し、差は一人以内
    def test_total_and_difference_hold_for_many_cases(self):
        for people in range(0, 60):
            for capacity in range(1, 9):
                result = seating_chart(people, capacity)
                self.assertEqual(sum(result), people)
                if result:
                    self.assertLessEqual(max(result) - min(result), 1)
                    self.assertLessEqual(max(result), capacity)

    # 試験名: 人数が 0 なら空の一覧を返す
    def test_zero_people_gives_empty_list(self):
        self.assertEqual(seating_chart(0, 4), [])

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_out_of_range_inputs(self):
        with self.assertRaises(ValueError):
            seating_chart(-1, 4)
        with self.assertRaises(ValueError):
            seating_chart(10, 0)
        with self.assertRaises(ValueError):
            seating_chart(10, -2)

    # 試験名: 整数でない入力や真偽値は ValueError
    def test_rejects_non_integer_inputs(self):
        with self.assertRaises(ValueError):
            seating_chart(10.5, 4)
        with self.assertRaises(ValueError):
            seating_chart(True, 4)
        with self.assertRaises(ValueError):
            seating_chart(10, "4")

    # 試験名: 結果の単位（人）と表示の形を確かめる
    def test_result_is_list_of_int_people_per_table(self):
        result = seating_chart(7, 3)
        self.assertIsInstance(result, list)
        self.assertTrue(all(isinstance(count, int) for count in result))
        self.assertEqual(result, [3, 2, 2])


if __name__ == "__main__":
    unittest.main()
