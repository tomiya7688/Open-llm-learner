# utility_debit（U4706）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"締めの日から引き落とし日を求める計算、月末の頭打ち、入力の検査を試験する"}}
import unittest

from utility_debit import utility_debit_date


class UtilityDebitDateTest(unittest.TestCase):
    # {"責務":{"UtilityDebitDateTest":"utility_debit_date の計算結果と拒否する入力を試験する"}}

    # 試験名: 締めの日から振替の日までの日数を数え、引き落とし日を返す
    def test_counts_days_from_closing_to_debit(self):
        # 三月末の締めから四月二十七日の振替までは二十七日
        result = utility_debit_date("2026-03-31", 27)
        self.assertEqual(result, {"引き落とし日": "2026-04-27", "日数": 27})

    # 締めの日より前に振替の日が来る時は、同じ月の振替日を選ぶ
    def test_uses_same_month_when_debit_is_after_closing(self):
        result = utility_debit_date("2026-04-10", 27)
        self.assertEqual(result["引き落とし日"], "2026-04-27")
        self.assertEqual(result["日数"], 17)

    # 締めの日当日は次の月の振替日を選ぶ（締めの日より後が条件）
    def test_closing_day_itself_moves_to_next_month(self):
        result = utility_debit_date("2026-04-27", 27)
        self.assertEqual(result["引き落とし日"], "2026-05-27")
        self.assertEqual(result["日数"], 30)

    # 十二月の締めの後は翌年一月の振替日になる
    def test_december_closing_rolls_into_next_year(self):
        result = utility_debit_date("2026-12-20", 5)
        self.assertEqual(result, {"引き落とし日": "2027-01-05", "日数": 16})

    # 振替の日が月の日数より大きい時は、その月の末日にする（二月の三十一日など）
    def test_debit_day_clamped_to_month_end(self):
        result = utility_debit_date("2026-02-10", 31)
        self.assertEqual(result, {"引き落とし日": "2026-02-28", "日数": 18})

    # 閏年の二月は二十九日が末日になる
    def test_leap_year_february_has_29_days(self):
        result = utility_debit_date("2028-01-31", 31)
        self.assertEqual(result["引き落とし日"], "2028-02-29")

    # 振替の日が範囲の外、または整数でない時は拒否する
    def test_rejects_debit_day_out_of_range_or_not_int(self):
        for bad in (0, 32, -1, True, 27.0, "27"):
            with self.assertRaises(ValueError):
                utility_debit_date("2026-04-10", bad)

    # 締めの日の形式が不正、または存在しない日付は拒否する
    def test_rejects_bad_closing_date(self):
        with self.assertRaises(ValueError):
            utility_debit_date("2026/04/10", 27)
        with self.assertRaises(ValueError):
            utility_debit_date("2026-02-30", 27)
