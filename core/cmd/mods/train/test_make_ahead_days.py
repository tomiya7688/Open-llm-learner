# make_ahead_days（U5511）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"作り置きの保存の日数の対応表と、拒否する入力を試験する"}}
import unittest

from make_ahead_days import make_ahead_days


class MakeAheadDaysTest(unittest.TestCase):
    # {"責務":{"MakeAheadDaysTest":"make_ahead_days の対応表の値と拒否する入力を試験する"}}

    # 試験名: 対応表の代表的な値を返す
    def test_table_values(self):
        # 和え物は 2 日、煮物は 3 日、カレーは 4 日、漬物は 14 日
        self.assertEqual(make_ahead_days("和え物"), 2)
        self.assertEqual(make_ahead_days("煮物"), 3)
        self.assertEqual(make_ahead_days("カレー"), 4)
        self.assertEqual(make_ahead_days("漬物"), 14)

    # 試験名: 対応表に無い種類や文字列でない入力は ValueError
    def test_unknown_or_non_string_raises(self):
        # 表に無い種類
        with self.assertRaises(ValueError):
            make_ahead_days("サラダ")
        # 前後に空白がある表記は一致しない
        with self.assertRaises(ValueError):
            make_ahead_days(" 煮物")
        # 文字列でない入力
        with self.assertRaises(ValueError):
            make_ahead_days(3)
        with self.assertRaises(ValueError):
            make_ahead_days(None)

    # 試験名: 結果は整数の日数で返る
    def test_result_is_int_days(self):
        # 戻り値の型は int で、単位は日
        days = make_ahead_days("漬物")
        self.assertIsInstance(days, int)
        self.assertEqual(days, 14)


if __name__ == "__main__":
    unittest.main()
