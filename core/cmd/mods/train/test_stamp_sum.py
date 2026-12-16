# stamp_sum（U4504）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"額面と枚数の組の一覧から切手の合計の額を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from stamp_sum import sum_stamp_values


class SumStampValuesTest(unittest.TestCase):
    # {"責務":{"SumStampValuesTest":"sum_stamp_values の計算結果と拒否する入力を試験する"}}

    # 試験名: 同じ額面は枚数で掛けて合計する
    def test_same_face_multiplied_by_count(self):
        # 84 円を 3 枚で 252 円、63 円を 2 枚で 126 円、合計は 378 円
        self.assertEqual(sum_stamp_values([(84, 3), (63, 2)]), 378)
        # 同じ額面の組が別々にあっても、それぞれ掛けて足す
        self.assertEqual(sum_stamp_values([(84, 1), (84, 2)]), 252)

    # 枚数が 0 の組は合計に影響しない
    def test_zero_count_adds_nothing(self):
        self.assertEqual(sum_stamp_values([(84, 0), (63, 1)]), 63)

    # 空の一覧は合計 0 円とする
    def test_empty_list_is_zero(self):
        self.assertEqual(sum_stamp_values([]), 0)

    # 枚数が負の時は拒否する
    def test_rejects_negative_count(self):
        with self.assertRaises(ValueError):
            sum_stamp_values([(84, -1)])

    # 額面や枚数が整数でない時は拒否する
    def test_rejects_non_integer(self):
        with self.assertRaises(ValueError):
            sum_stamp_values([(84.5, 1)])
        with self.assertRaises(ValueError):
            sum_stamp_values([(84, True)])
