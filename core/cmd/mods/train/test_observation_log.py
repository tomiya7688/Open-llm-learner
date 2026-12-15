# observation_log（U3612）の試験。回数と最後の日、未観測の一覧、日付の形と行の形の拒否を確かめる。
import unittest

from observation_log import observation_summary


class ObservationSummaryTest(unittest.TestCase):
    # {"責務":"対象ごとの回数と最後の日を求めることを確かめる",
    #  "処理":["同じ対象が複数回あるとき、回数が数えられ、最後の日が最も新しい日になることを確かめる","初めて現れた順で並ぶことを確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":{}}
    def test_counts_and_last_date(self):
        rows = [
            ["2026-03-01", "月", "晴れ"],
            ["2026-02-10", "金星", "曇り"],
            ["2026-03-15", "月", "雨"],
            ["2026-01-31", "月", ""],
        ]
        r = observation_summary(rows, ["月", "金星"])
        self.assertEqual(
            list(r["counts"].items()),
            [
                ("月", {"count": 3, "last": "2026-03-15"}),
                ("金星", {"count": 1, "last": "2026-02-10"}),
            ],
        )

    # {"責務":"確かめたい対象のうち、観測の無いものだけを与えた順で一覧にすることを確かめる",
    #  "処理":["観測の無い対象が与えた順で並ぶことを確かめる","重複した対象名は一度だけ入ることを確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":{}}
    def test_unobserved_keeps_order_and_drops_duplicates(self):
        rows = [["2026-03-01", "月", "晴れ"]]
        r = observation_summary(rows, ["火星", "月", "木星", "火星"])
        self.assertEqual(r["unobserved"], ["火星", "木星"])

    # {"責務":"空の行の列では、回数が空で、全ての確かめたい対象が未観測になることを確かめる",
    #  "処理":["行が空のとき counts が空、unobserved が与えた対象と同じになることを確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":{}}
    def test_empty_rows(self):
        r = observation_summary([], ["月", "火星"])
        self.assertEqual(r["counts"], {})
        self.assertEqual(r["unobserved"], ["月", "火星"])

    # {"責務":"日付が YYYY-MM-DD 以外の形なら ValueError で拒否することを確かめる",
    #  "処理":["スラッシュ区切り・桁の不足・日付の無い形・末尾の改行を拒否することを確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":{}}
    def test_non_iso_date_forms_are_rejected(self):
        for bad in ["2026/03/01", "2026-3-1", "20260301", "2026-03-01\n", " 2026-03-01", "2026-03-01T00:00", "令和8年"]:
            with self.subTest(date=bad):
                with self.assertRaises(ValueError):
                    observation_summary([[bad, "月", "晴れ"]], [])

    # {"責務":"暦に無い日付を ValueError で拒否することを確かめる",
    #  "処理":["2 月 30 日・13 月・0 日が拒否されることを確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":{}}
    def test_impossible_calendar_date_is_rejected(self):
        for bad in ["2026-02-30", "2026-13-01", "2026-00-10", "2026-03-00"]:
            with self.subTest(date=bad):
                with self.assertRaises(ValueError):
                    observation_summary([[bad, "月", "晴れ"]], [])

    # {"責務":"閏年の 2 月 29 日は受け付け、平年の 2 月 29 日は拒否することを確かめる",
    #  "処理":["2024-02-29 が受け付けられ、2025-02-29 が拒否されることを確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":{}}
    def test_leap_day(self):
        r = observation_summary([["2024-02-29", "月", "晴れ"]], [])
        self.assertEqual(r["counts"]["月"]["last"], "2024-02-29")
        with self.assertRaises(ValueError):
            observation_summary([["2025-02-29", "月", "晴れ"]], [])

    # {"責務":"行の列の数が 3 でない、または行や列が list・tuple でない場合に拒否することを確かめる",
    #  "処理":["列が 2 つ・4 つの行、文字列の行、rows が文字列の場合を ValueError で拒否することを確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":{}}
    def test_bad_row_shape_is_rejected(self):
        with self.assertRaises(ValueError):
            observation_summary([["2026-03-01", "月"]], [])
        with self.assertRaises(ValueError):
            observation_summary([["2026-03-01", "月", "晴れ", "余分"]], [])
        with self.assertRaises(ValueError):
            observation_summary(["2026-03-01,月,晴れ"], [])
        with self.assertRaises(ValueError):
            observation_summary("2026-03-01", [])

    # {"責務":"対象名が空の文字列、空白だけ、または文字列でない場合に拒否することを確かめる",
    #  "処理":["対象名の空・空白・数値を ValueError で拒否することを確かめる","確かめたい対象の空も拒否することを確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":{}}
    def test_bad_target_name_is_rejected(self):
        for bad in ["", "   ", 3]:
            with self.subTest(target=bad):
                with self.assertRaises(ValueError):
                    observation_summary([["2026-03-01", bad, "晴れ"]], [])
                with self.assertRaises(ValueError):
                    observation_summary([], [bad])

    # {"責務":"天候が文字列でない場合に拒否し、空文字は受け付けることを確かめる",
    #  "処理":["天候が数値なら ValueError になることを確かめる","天候が空文字なら受け付けることを確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":{}}
    def test_weather_must_be_text(self):
        with self.assertRaises(ValueError):
            observation_summary([["2026-03-01", "月", 5]], [])
        r = observation_summary([["2026-03-01", "月", ""]], [])
        self.assertEqual(r["counts"]["月"]["count"], 1)

    # {"責務":"確かめたい対象の列が list・tuple でない場合に拒否することを確かめる",
    #  "処理":["targets が文字列の場合に ValueError になることを確かめる"],
    #  "引数":{},
    #  "戻り値":{},
    #  "エラー":{}}
    def test_targets_must_be_list(self):
        with self.assertRaises(ValueError):
            observation_summary([], "月")


if __name__ == "__main__":
    unittest.main()
