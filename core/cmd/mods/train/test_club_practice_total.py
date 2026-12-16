# club_practice_total（U4710）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"練習時間の合計と平均の計算、丸め、入力の検査を試験する"}}
import unittest

from club_practice_total import club_practice_totals


class ClubPracticeTotalsTest(unittest.TestCase):
    # {"責務":{"ClubPracticeTotalsTest":"club_practice_totals の計算結果と拒否する入力を試験する"}}

    # 試験名: 日ごとの分数を足し、週の合計と一日の平均を返す
    def test_sums_days_and_averages(self):
        # 60 + 90 + 0 + 45 + 75 + 30 + 60 = 360 分、一日の平均は 360 ÷ 7 = 51.43… → 51.4
        result = club_practice_totals([60, 90, 0, 45, 75, 30, 60])
        self.assertEqual(result, {"週の合計": 360, "一日の平均": 51.4})

    # 平均が割り切れる時はそのままの値になる
    def test_exact_average(self):
        result = club_practice_totals([30, 30, 30])
        self.assertEqual(result, {"週の合計": 90, "一日の平均": 30.0})

    # 小数第二位が五の時は切り上げる（四捨五入）
    def test_average_half_rounds_up(self):
        # 1 + 2 = 3 分、平均 1.5 は小数第一位で 1.5
        self.assertEqual(club_practice_totals([1, 2])["一日の平均"], 1.5)
        # 1 + 0 + 0 + 0 = 1 分、平均 0.25 は小数第一位で 0.3
        self.assertEqual(club_practice_totals([1, 0, 0, 0])["一日の平均"], 0.3)

    # 練習が一日だけの時は、その分数がそのまま合計と平均になる
    def test_single_day(self):
        self.assertEqual(club_practice_totals([120]), {"週の合計": 120, "一日の平均": 120.0})

    # 日数が 0（空のリスト）の時は拒否する
    def test_rejects_empty_list(self):
        with self.assertRaises(ValueError):
            club_practice_totals([])

    # 分数が負の数、整数でない、または bool の時は拒否する
    def test_rejects_bad_minutes(self):
        for bad in ([10, -1], [10, 2.5], [10, True], [10, "30"]):
            with self.assertRaises(ValueError):
                club_practice_totals(bad)

    # 入力がリストでない時は拒否する
    def test_rejects_non_list_input(self):
        with self.assertRaises(ValueError):
            club_practice_totals((60, 30))
