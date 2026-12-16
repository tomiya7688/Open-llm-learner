# agenda_time（U4404）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"持ち時間の配分の合計、余りの配り方、重みの検査を試験する"}}
import unittest

from agenda_time import allocate_minutes


class AllocateMinutesTest(unittest.TestCase):
    # {"責務":{"AllocateMinutesTest":"allocate_minutes の配分結果と拒否する入力を試験する"}}

    # 試験名: 合計の分を超えず、余りは先頭から一分ずつ配る
    def test_total_is_kept_and_remainder_goes_first(self):
        # 10 分を三等分すると 3・3・3 で 1 分余るので、先頭に 1 分を足す
        result = allocate_minutes(10, [1, 1, 1])
        self.assertEqual(result, [4, 3, 3])
        self.assertEqual(sum(result), 10)

    # 重みの比に応じて配分し、合計は総時間と一致する
    def test_proportional_allocation(self):
        self.assertEqual(allocate_minutes(60, [1, 2, 3]), [10, 20, 30])
        result = allocate_minutes(100, [1, 1, 2])
        self.assertEqual(result, [25, 25, 50])

    # 総時間が 0 分なら、すべての議事は 0 分になる
    def test_zero_total(self):
        self.assertEqual(allocate_minutes(0, [2, 5]), [0, 0])

    # 重みが空、0 以下、数でない、または総時間が負の時は拒否する
    def test_rejects_bad_weights_and_total(self):
        with self.assertRaises(ValueError):
            allocate_minutes(10, [])
        with self.assertRaises(ValueError):
            allocate_minutes(10, [1, 0])
        with self.assertRaises(ValueError):
            allocate_minutes(10, [1, -2])
        with self.assertRaises(ValueError):
            allocate_minutes(10, ["1", 2])
        with self.assertRaises(ValueError):
            allocate_minutes(-1, [1])


if __name__ == "__main__":
    unittest.main()
