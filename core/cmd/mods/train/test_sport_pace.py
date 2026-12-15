#!/usr/bin/env python3
# 練習の距離と時間の集計（sport_pace）の試験: 種目別・週別の合計、100m あたりのペース、距離の無い行の扱い、不正な入力の ValueError。
# {"責務":{"SportPaceTest":"summarize_practice が設計どおりに集計し、不正な入力を ValueError で止めることを確かめる"},
#  "処理":["合計と ISO 週の区切りを確かめる","ペースの計算と小数第1位の四捨五入を確かめる","距離の無い行をペースから外すことを確かめる","不正な行・型を ValueError にすることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sport_pace  # noqa: E402


class SportPaceTest(unittest.TestCase):
    # {"責務":{"SportPaceTest":"練習の集計の試験"},"処理":["種目別・週別・ペースの値を確かめる","不正な入力の例外を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_totals_by_event(self):
        # {"責務":{"test_totals_by_event":"種目別の時間と距離の合計を確かめる"},"処理":["同じ種目の行を合計する"],"引数":[],"戻り値":[],"副作用":{}}
        rows = [
            {"date": "2026-01-05", "event": "水泳", "minutes": 30, "meters": 1000},
            {"date": "2026-01-07", "event": "水泳", "minutes": 20, "meters": 500},
            {"date": "2026-01-07", "event": "ランニング", "minutes": 45},
        ]
        out = sport_pace.summarize_practice(rows)
        self.assertEqual(out["by_event"]["水泳"]["minutes"], 50)
        self.assertEqual(out["by_event"]["水泳"]["meters"], 1500)
        self.assertEqual(out["by_event"]["ランニング"]["minutes"], 45)
        self.assertEqual(out["by_event"]["ランニング"]["meters"], 0)

    def test_pace_per_100m(self):
        # {"責務":{"test_pace_per_100m":"100m あたりのペースを小数第1位で出すことを確かめる"},"処理":["30分で1000m は 3.0 分","50分で1500m は 3.333… を 3.3 にする"],"引数":[],"戻り値":[],"副作用":{}}
        rows = [
            {"date": "2026-01-05", "event": "水泳", "minutes": 30, "meters": 1000},
            {"date": "2026-01-07", "event": "水泳", "minutes": 20, "meters": 500},
        ]
        out = sport_pace.summarize_practice(rows)
        self.assertEqual(out["by_event"]["水泳"]["pace_min_per_100m"], 3.3)

    def test_pace_rounds_half_up(self):
        # {"責務":{"test_pace_rounds_half_up":"ペースの小数第1位を半分切り上げで丸めることを確かめる"},"処理":["100m あたり 2.25 分を 2.3 にする"],"引数":[],"戻り値":[],"副作用":{}}
        rows = [{"date": "2026-02-01", "event": "走", "minutes": 9, "meters": 400}]
        out = sport_pace.summarize_practice(rows)
        # 9 ÷ 400 × 100 = 2.25
        self.assertEqual(out["by_event"]["走"]["pace_min_per_100m"], 2.3)

    def test_rows_without_distance_are_excluded_from_pace(self):
        # {"責務":{"test_rows_without_distance_are_excluded_from_pace":"距離の無い行の時間がペースに混ざらないことを確かめる"},"処理":["距離のある行は 2.0 分、距離の無い行を足しても 2.0 のままにする"],"引数":[],"戻り値":[],"副作用":{}}
        rows = [
            {"date": "2026-01-05", "event": "水泳", "minutes": 20, "meters": 1000},
            {"date": "2026-01-06", "event": "水泳", "minutes": 60},
        ]
        out = sport_pace.summarize_practice(rows)
        self.assertEqual(out["by_event"]["水泳"]["minutes"], 80)
        self.assertEqual(out["by_event"]["水泳"]["pace_min_per_100m"], 2.0)

    def test_pace_is_none_without_any_distance(self):
        # {"責務":{"test_pace_is_none_without_any_distance":"距離の無い種目のペースが None になることを確かめる"},"処理":["距離の無い種目を集計する"],"引数":[],"戻り値":[],"副作用":{}}
        rows = [{"date": "2026-01-05", "event": "筋トレ", "minutes": 40}]
        out = sport_pace.summarize_practice(rows)
        self.assertIsNone(out["by_event"]["筋トレ"]["pace_min_per_100m"])

    def test_weeks_use_iso_week_monday_start(self):
        # {"責務":{"test_weeks_use_iso_week_monday_start":"ISO 週（月曜始まり）で週を区切ることを確かめる"},"処理":["日曜と月曜が別の週になることを確かめる","年をまたぐ週は ISO の年で書くことを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        rows = [
            {"date": "2026-01-04", "event": "走", "minutes": 10},  # 日曜: 2026-W01（2026-01-01 を含む ISO 週の最終日）
            {"date": "2026-01-05", "event": "走", "minutes": 20},  # 月曜: 2026-W02
            {"date": "2025-12-29", "event": "走", "minutes": 5},   # 月曜: 2026-W01（年は ISO の年で書く）
        ]
        out = sport_pace.summarize_practice(rows)
        self.assertEqual(list(out["by_week"].keys()), ["2026-W01", "2026-W02"])
        self.assertEqual(out["by_week"]["2026-W01"]["minutes"], 15)
        self.assertEqual(out["by_week"]["2026-W02"]["minutes"], 20)

    def test_accepts_date_objects(self):
        # {"責務":{"test_accepts_date_objects":"date の実体も日付として受けることを確かめる"},"処理":["date を渡して週が付くことを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        import datetime
        rows = [{"date": datetime.date(2026, 3, 2), "event": "走", "minutes": 12, "meters": 2000}]
        out = sport_pace.summarize_practice(rows)
        self.assertIn("2026-W10", out["by_week"])

    def test_empty_rows(self):
        # {"責務":{"test_empty_rows":"行が空なら両方の集計が空になることを確かめる"},"処理":["空の list を渡す"],"引数":[],"戻り値":[],"副作用":{}}
        out = sport_pace.summarize_practice([])
        self.assertEqual(out, {"by_event": {}, "by_week": {}})

    def test_does_not_mutate_input(self):
        # {"責務":{"test_does_not_mutate_input":"引数の行を書き換えないことを確かめる"},"処理":["行の dict を複製して比べる"],"引数":[],"戻り値":[],"副作用":{}}
        rows = [{"date": "2026-01-05", "event": "水泳", "minutes": 30, "meters": 1000}]
        before = [dict(r) for r in rows]
        sport_pace.summarize_practice(rows)
        self.assertEqual(rows, before)

    def test_invalid_inputs_raise_value_error(self):
        # {"責務":{"test_invalid_inputs_raise_value_error":"不正な入力が ValueError になることを確かめる"},"処理":["list でない・行が dict でない・時間が 0・距離が 0・日付が不正・bool の数などを順に渡す"],"引数":[],"戻り値":[],"副作用":{}}
        good = {"date": "2026-01-05", "event": "水泳", "minutes": 30, "meters": 1000}
        bad_cases = [
            "not a list",
            [["2026-01-05", "水泳", 30]],
            [{"date": "2026-01-05", "event": "水泳"}],
            [dict(good, minutes=0)],
            [dict(good, minutes=-5)],
            [dict(good, meters=0)],
            [dict(good, meters=-1)],
            [dict(good, date="2026/01/05")],
            [dict(good, date="2026-02-30")],
            [dict(good, event="")],
            [dict(good, minutes=True)],
            [dict(good, minutes="30")],
            [dict(good, minutes=float("nan"))],
            [dict(good, meters=float("inf"))],
        ]
        for rows in bad_cases:
            with self.subTest(rows=rows):
                with self.assertRaises(ValueError):
                    sport_pace.summarize_practice(rows)


if __name__ == "__main__":
    unittest.main()
