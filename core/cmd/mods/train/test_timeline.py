# 年表（timeline.py）の試験。西暦の三つの表記、年だけの無視、同日の出現順、不正な日付の除外を確かめる。
# {"責務":{"TimelineTest":"extract_dates と sort_events の振る舞いを unittest で確かめる"},
#  "補足":"標準ライブラリの unittest だけを使う。実行は cd core/cmd/mods/train && python3 -m unittest test_timeline -q"}
import unittest
from datetime import date

from timeline import extract_dates, sort_events


# {"責務":{"TimelineTest":"年表の日付抽出と並べ替えの試験をまとめる"}}
class TimelineTest(unittest.TestCase):

    # {"責務":{"test_kanji_notation":"漢字の年月日（2026年12月14日）を拾う"}}
    def test_kanji_notation(self):
        self.assertEqual(extract_dates("会議は2026年12月14日に行う。"), [date(2026, 12, 14)])

    # {"責務":{"test_slash_notation":"スラッシュ区切り（2026/12/14）を拾う"}}
    def test_slash_notation(self):
        self.assertEqual(extract_dates("期限は 2026/12/14 です"), [date(2026, 12, 14)])

    # {"責務":{"test_hyphen_notation":"ハイフン区切り（2026-12-14）を拾う"}}
    def test_hyphen_notation(self):
        self.assertEqual(extract_dates("作成日 2026-12-14"), [date(2026, 12, 14)])

    # {"責務":{"test_three_notations_in_order":"三つの表記が混ざっても出現順に全部拾う"}}
    def test_three_notations_in_order(self):
        text = "2026-01-02 の次に 2025年3月4日、最後に 2024/5/6"
        self.assertEqual(
            extract_dates(text),
            [date(2026, 1, 2), date(2025, 3, 4), date(2024, 5, 6)],
        )

    # {"責務":{"test_year_only_is_ignored":"年だけの表記（2026年）は拾わない"}}
    def test_year_only_is_ignored(self):
        self.assertEqual(extract_dates("2026年に開始し、2027年を目標にする"), [])

    # {"責務":{"test_year_month_without_day_is_ignored":"年月だけ（2026年12月）は拾わない"}}
    def test_year_month_without_day_is_ignored(self):
        self.assertEqual(extract_dates("2026年12月の予定"), [])

    # {"責務":{"test_same_day_keeps_appearance_order":"同じ日付の並べ替えで出現順が保たれる"}}
    def test_same_day_keeps_appearance_order(self):
        events = [
            (date(2026, 12, 14), "A"),
            (date(2026, 1, 1), "B"),
            (date(2026, 12, 14), "C"),
            (date(2026, 1, 1), "D"),
        ]
        self.assertEqual(
            sort_events(events),
            [
                (date(2026, 1, 1), "B"),
                (date(2026, 1, 1), "D"),
                (date(2026, 12, 14), "A"),
                (date(2026, 12, 14), "C"),
            ],
        )

    # {"責務":{"test_extract_then_sort":"抽出した日付を並べ替えると昇順になる"}}
    def test_extract_then_sort(self):
        dates = extract_dates("2026-12-14 と 2025/01/05 と 2026年2月1日")
        events = [(d, str(i)) for i, d in enumerate(dates)]
        self.assertEqual(
            [e[0] for e in sort_events(events)],
            [date(2025, 1, 5), date(2026, 2, 1), date(2026, 12, 14)],
        )

    # {"責務":{"test_invalid_date_is_excluded":"2 月 30 日などの不正な日付は除く"}}
    def test_invalid_date_is_excluded(self):
        text = "2026年2月30日 と 2026/02/29 と 2025-13-01 と 2026-04-31"
        self.assertEqual(extract_dates(text), [])

    # {"責務":{"test_valid_leap_day_is_kept":"うるう年の 2 月 29 日は正しい日付として残す"}}
    def test_valid_leap_day_is_kept(self):
        self.assertEqual(extract_dates("2024年2月29日"), [date(2024, 2, 29)])

    # {"責務":{"test_digits_inside_longer_number_are_not_matched":"長い数字の一部は日付として拾わない"}}
    def test_digits_inside_longer_number_are_not_matched(self):
        self.assertEqual(extract_dates("番号 12026/12/14 は対象外"), [])

    # {"責務":{"test_empty_text":"空の文字列は空の一覧を返す"}}
    def test_empty_text(self):
        self.assertEqual(extract_dates(""), [])
        self.assertEqual(sort_events([]), [])


if __name__ == "__main__":
    unittest.main()
