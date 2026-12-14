# time_tools（U2202）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"test_time_tools":"時間と暦の部品の正しい結果と、不正な入力の拒否を確かめる"},
#  "処理":["旧暦の換算（閏月の区別・表にない日付・重複の拒否）を試す","潮汐・時刻表・成長曲線・予約の重複・メトロノームの記録を試す"],
#  "引数":{},"戻り値":"unittest の結果（最後の行が OK なら成功）","副作用":{"ファイル":"なし"}}
import datetime
import unittest

import time_tools as tt

# 試験用の旧暦の対応表（架空の値。閏月の行を一つ含む）
LUNAR_TABLE = [
    {"solar": "2025-01-29", "year": 2025, "month": 1, "day": 1},
    {"solar": "2025-02-28", "year": 2025, "month": 2, "day": 1},
    {"solar": "2025-07-25", "year": 2025, "month": 6, "day": 1},
    {"solar": "2025-08-23", "year": 2025, "month": 6, "day": 1, "leap": True},
]

# 試験用の標準値の表（月齢と標準値）
GROWTH_TABLE = [
    {"month": 0, "value": 3.0},
    {"month": 1, "value": 4.0},
    {"month": 2, "value": 5.0},
]


# {"責務":{"TestLunar":"旧暦の換算の試験"},
#  "処理":["太陽暦から旧暦へ、旧暦から太陽暦へ換算する","閏月を区別する","表にない日付・不正な表を拒否する"],
#  "戻り値":"なし","副作用":{"ファイル":"なし"}}
class TestLunar(unittest.TestCase):
    # {"責務":{"test_solar_to_lunar":"太陽暦の日付が表の行に換算されることを確かめる"},
    #  "処理":["表にある日付を換算する","年・月・日・閏月と根拠の行を確かめる"],"戻り値":"なし"}
    def test_solar_to_lunar(self):
        result = tt.solar_to_lunar("2025-02-28", LUNAR_TABLE)
        self.assertEqual(result["lunar"], {"year": 2025, "month": 2, "day": 1, "leap": False})
        self.assertEqual(result["basis"], {"solar": "2025-02-28"})

    # {"責務":{"test_leap_month_is_distinct":"閏月の行が通常の月と区別されることを確かめる"},
    #  "処理":["閏月の日付を換算して閏フラグを確かめる","閏月の文字列に「閏」が入ることを確かめる"],"戻り値":"なし"}
    def test_leap_month_is_distinct(self):
        result = tt.solar_to_lunar("2025-08-23", LUNAR_TABLE)
        self.assertTrue(result["lunar"]["leap"])
        self.assertIn("閏6月", result["text"])

    # {"責務":{"test_lunar_to_solar_respects_leap":"旧暦から太陽暦へ換算するとき閏月の指定が効くことを確かめる"},
    #  "処理":["通常の 6 月と閏 6 月をそれぞれ換算する","それぞれ別の太陽暦の日付になることを確かめる"],"戻り値":"なし"}
    def test_lunar_to_solar_respects_leap(self):
        normal = tt.lunar_to_solar(2025, 6, 1, False, LUNAR_TABLE)
        leap = tt.lunar_to_solar(2025, 6, 1, True, LUNAR_TABLE)
        self.assertEqual(normal["solar"], "2025-07-25")
        self.assertEqual(leap["solar"], "2025-08-23")

    # {"責務":{"test_date_not_in_table_is_rejected":"表にない日付は換算せず拒否することを確かめる"},
    #  "処理":["表にない太陽暦・旧暦の日付を渡す"],"戻り値":"なし"}
    def test_date_not_in_table_is_rejected(self):
        with self.assertRaises(ValueError):
            tt.solar_to_lunar("2030-01-01", LUNAR_TABLE)
        with self.assertRaises(ValueError):
            tt.lunar_to_solar(2030, 1, 1, False, LUNAR_TABLE)

    # {"責務":{"test_bad_table_is_rejected":"不正な対応表（空・重複・範囲外）を拒否することを確かめる"},
    #  "処理":["空の表、太陽暦の重複、旧暦の月の範囲外を渡す"],"戻り値":"なし"}
    def test_bad_table_is_rejected(self):
        with self.assertRaises(ValueError):
            tt.solar_to_lunar("2025-01-29", [])
        dup_solar = LUNAR_TABLE + [{"solar": "2025-01-29", "year": 2024, "month": 12, "day": 1}]
        with self.assertRaises(ValueError):
            tt.solar_to_lunar("2025-01-29", dup_solar)
        bad_month = [{"solar": "2025-01-29", "year": 2025, "month": 13, "day": 1}]
        with self.assertRaises(ValueError):
            tt.solar_to_lunar("2025-01-29", bad_month)

    # {"責務":{"test_invalid_date_is_rejected":"存在しない日付や形式違いを拒否することを確かめる"},
    #  "処理":["2月30日と形式違いの文字列を渡す"],"戻り値":"なし"}
    def test_invalid_date_is_rejected(self):
        with self.assertRaises(ValueError):
            tt.solar_to_lunar("2025-02-30", LUNAR_TABLE)
        with self.assertRaises(ValueError):
            tt.solar_to_lunar("2025/02/28", LUNAR_TABLE)
        with self.assertRaises(ValueError):
            tt.solar_to_lunar(datetime.datetime(2025, 2, 28, 9, 0), LUNAR_TABLE)


# {"責務":{"TestTide":"潮汐の点の表示の試験"},
#  "処理":["点を時刻順に並べる","最高と最低を入力された点から選ぶ","推算をしないこと・不正な入力を確かめる"],
#  "戻り値":"なし","副作用":{"ファイル":"なし"}}
class TestTide(unittest.TestCase):
    # {"責務":{"test_sorted_with_max_and_min":"時刻順の並びと最高・最低を確かめる"},
    #  "処理":["順不同の点を渡す","時刻順、最高、最低を確かめる"],"戻り値":"なし"}
    def test_sorted_with_max_and_min(self):
        result = tt.tide_points_display([("12:00", 150), ("06:00", 20.5), ("09:30", 90)])
        self.assertEqual([p["time"] for p in result["points"]], ["06:00", "09:30", "12:00"])
        self.assertEqual(result["max"], {"time": "12:00", "height_cm": 150})
        self.assertEqual(result["min"], {"time": "06:00", "height_cm": 20.5})

    # {"責務":{"test_no_interpolation":"入力された点の数だけ表示され、推算されないことを確かめる"},
    #  "処理":["二点を渡す","表示の行数と note を確かめる"],"戻り値":"なし"}
    def test_no_interpolation(self):
        result = tt.tide_points_display([("00:00", 10), ("06:00", 100)])
        self.assertEqual(len(result["text"].split("\n")), 2)
        self.assertIn("推算はしていません", result["note"])

    # {"責務":{"test_invalid_points_are_rejected":"空・時刻の重複・形式違い・bool の潮位を拒否することを確かめる"},
    #  "処理":["各種の不正な点を渡す"],"戻り値":"なし"}
    def test_invalid_points_are_rejected(self):
        with self.assertRaises(ValueError):
            tt.tide_points_display([])
        with self.assertRaises(ValueError):
            tt.tide_points_display([("06:00", 1), ("06:00", 2)])
        with self.assertRaises(ValueError):
            tt.tide_points_display([("24:00", 1)])
        with self.assertRaises(ValueError):
            tt.tide_points_display([("06:00", True)])


# {"責務":{"TestTimetable":"時刻表の作成の試験"},
#  "処理":["時刻順に並べる","同じ時刻は入力の順を保つ","不正な行を拒否する"],
#  "戻り値":"なし","副作用":{"ファイル":"なし"}}
class TestTimetable(unittest.TestCase):
    # {"責務":{"test_order_and_stable_ties":"時刻順と同じ時刻の入力順を確かめる"},
    #  "処理":["同じ時刻の二行を含む一覧を渡す","並びと表示を確かめる"],"戻り値":"なし"}
    def test_order_and_stable_ties(self):
        result = tt.build_timetable([("10:00", "B"), ("09:00", "A"), ("10:00", "C")])
        self.assertEqual([r["item"] for r in result["rows"]], ["A", "B", "C"])
        self.assertEqual(result["text"], "09:00  A\n10:00  B\n10:00  C")

    # {"責務":{"test_invalid_rows_are_rejected":"空の一覧・空の内容・形式違いを拒否することを確かめる"},
    #  "処理":["不正な行を渡す"],"戻り値":"なし"}
    def test_invalid_rows_are_rejected(self):
        with self.assertRaises(ValueError):
            tt.build_timetable([])
        with self.assertRaises(ValueError):
            tt.build_timetable([("09:00", "  ")])
        with self.assertRaises(ValueError):
            tt.build_timetable([("9:00", "A")])


# {"責務":{"TestGrowth":"成長曲線の差の試験"},
#  "処理":["標準値との差と比を求める","表にない月齢・不正な表を拒否する"],
#  "戻り値":"なし","副作用":{"ファイル":"なし"}}
class TestGrowth(unittest.TestCase):
    # {"責務":{"test_difference_and_percent":"測定値と標準値の差と比を確かめる"},
    #  "処理":["月齢 1 で測定値 4.5 を渡す","差 0.5 と比 112.5 を確かめる"],"戻り値":"なし"}
    def test_difference_and_percent(self):
        result = tt.growth_difference(1, 4.5, GROWTH_TABLE, unit="kg")
        self.assertAlmostEqual(result["difference"], 0.5)
        self.assertAlmostEqual(result["percent"], 112.5)
        self.assertIn("差 +0.5kg", result["text"])

    # {"責務":{"test_missing_month_and_bad_table":"表にない月齢・重複・負の測定値を拒否することを確かめる"},
    #  "処理":["表にない月齢、重複した月齢、測定値 0 を渡す"],"戻り値":"なし"}
    def test_missing_month_and_bad_table(self):
        with self.assertRaises(ValueError):
            tt.growth_difference(12, 4.5, GROWTH_TABLE)
        with self.assertRaises(ValueError):
            tt.growth_difference(1, 4.5, GROWTH_TABLE + [{"month": 1, "value": 9}])
        with self.assertRaises(ValueError):
            tt.growth_difference(1, 0, GROWTH_TABLE)


# {"責務":{"TestBookings":"予約の重複の検査の試験"},
#  "処理":["重なる組を見つける","端が接するだけの組を重ならないとする","不正な予約を拒否する"],
#  "戻り値":"なし","副作用":{"ファイル":"なし"}}
class TestBookings(unittest.TestCase):
    # {"責務":{"test_overlap_found_and_touching_ignored":"重なりの検出と、端が接するだけの扱いを確かめる"},
    #  "処理":["三件のうち二件が重なる一覧を渡す","重なりの組と範囲、接するだけの組を確かめる"],"戻り値":"なし"}
    def test_overlap_found_and_touching_ignored(self):
        bookings = [
            {"id": "a", "start": "10:00", "end": "11:00"},
            {"id": "b", "start": "10:30", "end": "12:00"},
            {"id": "c", "start": "12:00", "end": "13:00"},
        ]
        result = tt.find_overlapping_bookings(bookings)
        self.assertEqual(result["overlaps"], [{"a": "a", "b": "b", "range": "10:30-11:00"}])

    # {"責務":{"test_empty_and_invalid":"空の一覧は重なりなし、終了が開始以前や id 欠けは拒否することを確かめる"},
    #  "処理":["空の一覧を渡す","終了が開始以前、id が空の予約を渡す"],"戻り値":"なし"}
    def test_empty_and_invalid(self):
        self.assertEqual(tt.find_overlapping_bookings([])["text"], "重なりはありません")
        with self.assertRaises(ValueError):
            tt.find_overlapping_bookings([{"id": "a", "start": "11:00", "end": "10:00"}])
        with self.assertRaises(ValueError):
            tt.find_overlapping_bookings([{"id": "", "start": "10:00", "end": "11:00"}])


# {"責務":{"TestMetronome":"メトロノームの記録の試験"},
#  "処理":["記録の追加が元の一覧を変えないことを確かめる","集計の値を確かめる","範囲外を拒否する"],
#  "戻り値":"なし","副作用":{"ファイル":"なし"}}
class TestMetronome(unittest.TestCase):
    # {"責務":{"test_add_does_not_mutate_input":"記録の追加で元の一覧が変わらないことを確かめる"},
    #  "処理":["空の一覧に一件足す","元の一覧が空のままで、新しい一覧に一件あることを確かめる"],"戻り値":"なし"}
    def test_add_does_not_mutate_input(self):
        original = []
        updated = tt.add_metronome_record(original, "2026-12-01", 100, 10)
        self.assertEqual(original, [])
        self.assertEqual(updated, [{"date": "2026-12-01", "bpm": 100, "minutes": 10}])

    # {"責務":{"test_weighted_average":"時間で重み付けした平均と最高テンポを確かめる"},
    #  "処理":["二件の記録を足して集計する","回数・合計・最高・平均を確かめる"],"戻り値":"なし"}
    def test_weighted_average(self):
        log = tt.add_metronome_record([], "2026-12-01", 100, 10)
        log = tt.add_metronome_record(log, "2026-12-02", 160, 30)
        summary = tt.summarize_metronome_log(log)
        self.assertEqual(summary["sessions"], 2)
        self.assertEqual(summary["total_minutes"], 40)
        self.assertEqual(summary["max_bpm"], 160)
        self.assertEqual(summary["weighted_average_bpm"], 145.0)

    # {"責務":{"test_empty_summary":"記録が無いときの集計を確かめる"},
    #  "処理":["空の一覧を集計する"],"戻り値":"なし"}
    def test_empty_summary(self):
        summary = tt.summarize_metronome_log([])
        self.assertEqual(summary["sessions"], 0)
        self.assertIsNone(summary["weighted_average_bpm"])

    # {"責務":{"test_out_of_range_is_rejected":"テンポの範囲外・時間 0・bool を拒否することを確かめる"},
    #  "処理":["テンポ 10、時間 0、テンポに True を渡す"],"戻り値":"なし"}
    def test_out_of_range_is_rejected(self):
        with self.assertRaises(ValueError):
            tt.add_metronome_record([], "2026-12-01", 10, 5)
        with self.assertRaises(ValueError):
            tt.add_metronome_record([], "2026-12-01", 100, 0)
        with self.assertRaises(ValueError):
            tt.add_metronome_record([], "2026-12-01", True, 5)


if __name__ == "__main__":
    unittest.main()
