#!/usr/bin/env python3
# 近い誕生日の一覧の試験: 日数の近い順、上限の扱い、年またぎ・うるう日、不正な入力の拒否を確かめる。
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import birthday_list  # noqa: E402


class BirthdayListTest(unittest.TestCase):
    # {"責務":{"BirthdayListTest":"upcoming_birthdays の振る舞いを確かめる"},"処理":["近い順と上限を確かめる","年またぎとうるう日を確かめる","不正な入力が ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_sorted_by_days_until(self):
        # {"責務":{"test_sorted_by_days_until":"今日からの日数の近い順に返すことを確かめる"},"処理":["三人の誕生日を渡す","日数の昇順で、上限外の人が除かれることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        people = [("たろう", "1990-05-20"), ("はなこ", "1985-05-10"), ("じろう", "2000-06-01")]
        result = birthday_list.upcoming_birthdays(people, "2026-05-01", 30)
        self.assertEqual(
            result,
            [("はなこ", 9, "2026-05-10"), ("たろう", 19, "2026-05-20")],
        )

    def test_birthday_today_and_year_wrap(self):
        # {"責務":{"test_birthday_today_and_year_wrap":"今日の誕生日は 0 日、年をまたぐ誕生日は翌年の日付になることを確かめる"},"処理":["今日が誕生日の人を渡す","年末に翌年の誕生日を渡す"],"引数":[],"戻り値":[],"副作用":{}}
        result = birthday_list.upcoming_birthdays(
            [("きょう", "1990-12-31"), ("あした", "1990-01-01")], "2026-12-31", 1
        )
        self.assertEqual(result, [("きょう", 0, "2026-12-31"), ("あした", 1, "2027-01-01")])

    def test_leap_day_uses_next_leap_year(self):
        # {"責務":{"test_leap_day_uses_next_leap_year":"2 月 29 日の誕生日は次のうるう年の 2 月 29 日になることを確かめる"},"処理":["2027 年の 1 月に 2 月 29 日の誕生日を渡す","2028 年の 2 月 29 日が返ることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        result = birthday_list.upcoming_birthdays([("うるう", "2000-02-29")], "2027-01-01", 500)
        self.assertEqual(result, [("うるう", 424, "2028-02-29")])

    def test_invalid_inputs_raise_value_error(self):
        # {"責務":{"test_invalid_inputs_raise_value_error":"不正な名前・日付・日数が ValueError になることを確かめる"},"処理":["空の名前を拒否する","存在しない誕生日を拒否する","負の日数と bool の日数を拒否する","今日の日付の形式違いを拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        cases = [
            ([("", "1990-01-01")], "2026-01-01", 10),
            ([("たろう", "1990-02-30")], "2026-01-01", 10),
            ([("たろう", "1990/01/01")], "2026-01-01", 10),
            ([("たろう", "1990-01-01")], "2026-01-01", -1),
            ([("たろう", "1990-01-01")], "2026-01-01", True),
            ([("たろう", "1990-01-01")], "2026/01/01", 10),
        ]
        for people, today, within in cases:
            with self.subTest(people=people, today=today, within=within):
                with self.assertRaises(ValueError):
                    birthday_list.upcoming_birthdays(people, today, within)


if __name__ == "__main__":
    unittest.main()
