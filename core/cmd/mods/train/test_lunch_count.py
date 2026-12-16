#!/usr/bin/env python3
# 給食の数の集計の試験: 欠席を引いた人数の日ごとの計算と、不正な入力の拒否を確かめる。
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lunch_count  # noqa: E402


class LunchCountTest(unittest.TestCase):
    # {"責務":{"LunchCountTest":"lunch_count の振る舞いを確かめる"},"処理":["欠席を引いた人数を確かめる","不正な入力が ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_absences_are_subtracted_per_day(self):
        # {"責務":{"test_absences_are_subtracted_per_day":"欠席を引いた人数を日ごとに返すことを確かめる"},"処理":["二日分の人数と欠席を渡す","日付順に欠席を引いた数を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        days = [("2026-05-02", 30), ("2026-05-01", 28)]
        absences = [("2026-05-02", "あい"), ("2026-05-02", "うえ"), ("2026-05-01", "かき")]
        self.assertEqual(
            lunch_count.lunch_count(days, absences),
            [("2026-05-01", 27), ("2026-05-02", 28)],
        )

    def test_day_without_absence_keeps_headcount(self):
        # {"責務":{"test_day_without_absence_keeps_headcount":"欠席が無い日は人数がそのまま給食の数になることを確かめる"},"処理":["欠席の無い日を含めて渡す"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(lunch_count.lunch_count([("2026-05-01", 20)], []), [("2026-05-01", 20)])

    def test_invalid_inputs_raise_value_error(self):
        # {"責務":{"test_invalid_inputs_raise_value_error":"不正な入力が ValueError になることを確かめる"},"処理":["負の人数・bool の人数を拒否する","同じ日付の重複を拒否する","days に無い日の欠席を拒否する","同じ名前の欠席の重複を拒否する","欠席者数が人数を超える場合を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        bad_cases = [
            ([("2026-05-01", -1)], []),
            ([("2026-05-01", True)], []),
            ([("2026-05-01", 5), ("2026-05-01", 6)], []),
            ([("2026-05-01", 5)], [("2026-05-02", "あい")]),
            ([("2026-05-01", 5)], [("2026-05-01", "あい"), ("2026-05-01", "あい")]),
            ([("2026-05-01", 1)], [("2026-05-01", "あい"), ("2026-05-01", "うえ")]),
            ([("2026-02-30", 1)], []),
        ]
        for days, absences in bad_cases:
            with self.subTest(days=days, absences=absences):
                with self.assertRaises(ValueError):
                    lunch_count.lunch_count(days, absences)


if __name__ == "__main__":
    unittest.main()
