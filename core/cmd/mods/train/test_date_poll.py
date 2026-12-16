#!/usr/bin/env python3
# 全員の空き日の突き合わせの試験（U4410）。共通の空き日、昇順、一人でも欠ける日の除外、不正な入力の ValueError を確かめる。
# {"責務":{"DatePollTest":"common_free_days の振る舞いを確かめる"},
#  "処理":["一人でも欠ける日を外すことを確かめる","結果が昇順で重複がないことを確かめる","不正な入力で ValueError になることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import date_poll  # noqa: E402


class DatePollTest(unittest.TestCase):
    # {"責務":{"DatePollTest":"全員の空き日の突き合わせを試験する"},"処理":["共通の日・昇順・不正入力を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_一人でも欠ける日は外す(self):
        # {"責務":{"test_一人でも欠ける日は外す":"全員が空いている日だけが残ることを確かめる"},"処理":["三人分の空き日を入れる","二日だけが残ることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        schedules = [
            ["2024-05-01", "2024-05-02", "2024-05-03"],
            ["2024-05-03", "2024-05-02"],
            ["2024-05-02", "2024-05-03", "2024-05-04"],
        ]
        self.assertEqual(date_poll.common_free_days(schedules), ["2024-05-02", "2024-05-03"])

    def test_結果は昇順で重複を含まない(self):
        # {"責務":{"test_結果は昇順で重複を含まない":"入力の順や重複によらず昇順・一意になることを確かめる"},"処理":["逆順と重複のある入力を入れる","昇順で一つずつになることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        schedules = [["2024-06-10", "2024-06-09", "2024-06-09"], ["2024-06-09", "2024-06-10"]]
        self.assertEqual(date_poll.common_free_days(schedules), ["2024-06-09", "2024-06-10"])

    def test_不正な入力はValueErrorにする(self):
        # {"責務":{"test_不正な入力はValueErrorにする":"人の一覧の空・存在しない日付・書式違いを拒否することを確かめる"},"処理":["人が一人もいない場合を拒否する","存在しない日付を拒否する","書式違いの日付を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            date_poll.common_free_days([])
        with self.assertRaises(ValueError):
            date_poll.common_free_days([["2024-02-30"]])
        with self.assertRaises(ValueError):
            date_poll.common_free_days([["2024/05/01"]])
        with self.assertRaises(ValueError):
            date_poll.common_free_days(["2024-05-01"])


if __name__ == "__main__":
    unittest.main()
