#!/usr/bin/env python3
# 和暦・元号の変換の試験: 各元号の初日と前日、元年の表記、閏年、不正な日付の拒否、to と from の往復。
# {"責務":{"WarekiTest":"和暦の変換が元号の表と暦の規則に従うことを確かめる"},
#  "処理":["各元号の初日と前日の表記を確かめる","元年の表記と閏年を確かめる","不正な日付・元号・年数・未来の日付を拒否することを確かめる","to_wareki の結果を from_wareki で戻し、元の日付に戻ることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import datetime
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wareki  # noqa: E402

# 和暦の表記（例: 令和8年12月14日、令和元年5月1日）を分けて読む正規表現。
WAREKI_PATTERN = re.compile(r"^(明治|大正|昭和|平成|令和)(元|\d+)年(\d+)月(\d+)日$")


def parse_text(text):
    # {"責務":{"parse_text":"和暦の表記を元号・年・月・日に分ける（試験用）"},"処理":["正規表現で分ける","元年の「元」を 1 として返す"],"引数":{"text":"和暦の表記"},"戻り値":"(元号, 年, 月, 日) の組","副作用":{},"エラー":{"ValueError":"表記の形式が合わない時"}}
    match = WAREKI_PATTERN.match(text)
    if match is None:
        raise ValueError(f"表記の形式が違います: {text}")
    era, year_text, month, day = match.groups()
    year = 1 if year_text == "元" else int(year_text)
    return era, year, int(month), int(day)


class WarekiTest(unittest.TestCase):
    # {"責務":{"WarekiTest":"和暦の変換の試験"},"処理":["元号の境界・元年・閏年・拒否・往復を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_meiji_first_day_and_day_before(self):
        # {"責務":{"test_meiji_first_day_and_day_before":"明治の初日と、その前日（範囲外）を確かめる"},"処理":["1868-10-23 は明治元年10月23日","1868-10-22 は ValueError"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(wareki.to_wareki(1868, 10, 23), "明治元年10月23日")
        with self.assertRaises(ValueError):
            wareki.to_wareki(1868, 10, 22)

    def test_taisho_boundary(self):
        # {"責務":{"test_taisho_boundary":"大正の初日と、明治の最終日を確かめる"},"処理":["1912-07-30 は大正元年","1912-07-29 は明治45年"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(wareki.to_wareki(1912, 7, 30), "大正元年7月30日")
        self.assertEqual(wareki.to_wareki(1912, 7, 29), "明治45年7月29日")

    def test_showa_boundary(self):
        # {"責務":{"test_showa_boundary":"昭和の初日と、大正の最終日付近を確かめる"},"処理":["1926-12-25 は昭和元年","1926-12-24 は大正15年"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(wareki.to_wareki(1926, 12, 25), "昭和元年12月25日")
        self.assertEqual(wareki.to_wareki(1926, 12, 24), "大正15年12月24日")

    def test_heisei_boundary(self):
        # {"責務":{"test_heisei_boundary":"平成の初日と、昭和の最終日を確かめる"},"処理":["1989-01-08 は平成元年","1989-01-07 は昭和64年"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(wareki.to_wareki(1989, 1, 8), "平成元年1月8日")
        self.assertEqual(wareki.to_wareki(1989, 1, 7), "昭和64年1月7日")

    def test_reiwa_boundary(self):
        # {"責務":{"test_reiwa_boundary":"令和の初日と、平成の最終日を確かめる"},"処理":["2019-05-01 は令和元年","2019-04-30 は平成31年"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(wareki.to_wareki(2019, 5, 1), "令和元年5月1日")
        self.assertEqual(wareki.to_wareki(2019, 4, 30), "平成31年4月30日")

    def test_gannen_notation(self):
        # {"責務":{"test_gannen_notation":"元年は「1年」ではなく「元年」と書かれることを確かめる"},"処理":["元年の表記に「元年」が使われる","2年目以降は数字で書かれる","年末の元年も元年と書かれる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertIn("元年", wareki.to_wareki(2019, 5, 1))
        self.assertNotIn("1年", wareki.to_wareki(2019, 5, 1))
        self.assertEqual(wareki.to_wareki(2020, 1, 1), "令和2年1月1日")
        self.assertEqual(wareki.to_wareki(1926, 12, 31), "昭和元年12月31日")

    def test_example_2026(self):
        # {"責務":{"test_example_2026":"仕様の例 2026-12-14 が令和8年12月14日になることを確かめる"},"処理":["to_wareki で例の表記を得る"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(wareki.to_wareki(2026, 12, 14), "令和8年12月14日")

    def test_leap_years(self):
        # {"責務":{"test_leap_years":"閏年の 2 月 29 日が正しく変換され、閏年でない年は拒否されることを確かめる"},"処理":["令和2年・平成12年・昭和3年の閏日を変換する","1900 年は閏年でないため 2 月 29 日を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(wareki.to_wareki(2020, 2, 29), "令和2年2月29日")
        self.assertEqual(wareki.to_wareki(2000, 2, 29), "平成12年2月29日")
        self.assertEqual(wareki.to_wareki(1928, 2, 29), "昭和3年2月29日")
        with self.assertRaises(ValueError):
            wareki.to_wareki(1900, 2, 29)

    def test_invalid_dates_rejected(self):
        # {"責務":{"test_invalid_dates_rejected":"存在しない日付と整数でない値を拒否することを確かめる"},"処理":["2 月 30 日、13 月、0 月、4 月 31 日を拒否する","文字列の年を拒否する","真偽値を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        for args in [(2026, 2, 30), (2026, 13, 1), (2026, 0, 1), (2026, 4, 31), (2026, 1, 0)]:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    wareki.to_wareki(*args)
        with self.assertRaises(ValueError):
            wareki.to_wareki("2026", 1, 1)
        with self.assertRaises(ValueError):
            wareki.to_wareki(True, 1, 1)

    def test_future_rejected(self):
        # {"責務":{"test_future_rejected":"今日より後の日付を拒否することを確かめる"},"処理":["今日の翌日を変換すると ValueError になる"],"引数":[],"戻り値":[],"副作用":{}}
        tomorrow = datetime.date.today() + datetime.timedelta(days=1)
        with self.assertRaises(ValueError):
            wareki.to_wareki(tomorrow.year, tomorrow.month, tomorrow.day)

    def test_from_wareki_examples(self):
        # {"責務":{"test_from_wareki_examples":"和暦から西暦への基本的な変換を確かめる"},"処理":["令和8年12月14日、平成31年4月30日などを変換する","元年は「元」の文字でも 1 と同じ結果になる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(wareki.from_wareki("令和", 8, 12, 14), (2026, 12, 14))
        self.assertEqual(wareki.from_wareki("平成", 31, 4, 30), (2019, 4, 30))
        self.assertEqual(wareki.from_wareki("令和", 1, 5, 1), (2019, 5, 1))
        self.assertEqual(wareki.from_wareki("令和", "元", 5, 1), (2019, 5, 1))
        self.assertEqual(wareki.from_wareki("昭和", "元", 12, 25), (1926, 12, 25))
        self.assertEqual(wareki.from_wareki("明治", 1, 10, 23), (1868, 10, 23))

    def test_from_wareki_boundaries_rejected(self):
        # {"責務":{"test_from_wareki_boundaries_rejected":"元号の期間の外や不正な入力を拒否することを確かめる"},"処理":["平成32年は令和2年に当たるので拒否する","令和元年4月30日は平成の期間なので拒否する","明治元年10月22日は範囲外なので拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        cases = [
            ("江戸", 1, 1, 1),
            ("平成", 32, 1, 1),
            ("令和", 1, 4, 30),
            ("明治", 1, 10, 22),
            ("令和", 0, 5, 1),
            ("令和", 1, 2, 30),
            ("令和", 1, 13, 1),
            ("令和", "一", 5, 1),
        ]
        for args in cases:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    wareki.from_wareki(*args)

    def test_from_wareki_future_rejected(self):
        # {"責務":{"test_from_wareki_future_rejected":"未来の年を指す和暦を拒否することを確かめる"},"処理":["今年の翌年に当たる令和の年数を指定し、ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        next_year = datetime.date.today().year + 1
        reiwa_year = next_year - 2019 + 1
        with self.assertRaises(ValueError):
            wareki.from_wareki("令和", reiwa_year, 1, 1)

    def test_round_trip_boundaries_daily(self):
        # {"責務":{"test_round_trip_boundaries_daily":"各元号の境界の前後を毎日、to と from で往復させて元の日付に戻ることを確かめる"},"処理":["境界の前後 10 日を毎日変換する","表記を parse_text で分け、from_wareki で西暦に戻す"],"引数":[],"戻り値":[],"副作用":{}}
        boundaries = [
            datetime.date(1868, 10, 23),
            datetime.date(1912, 7, 30),
            datetime.date(1926, 12, 25),
            datetime.date(1989, 1, 8),
            datetime.date(2019, 5, 1),
        ]
        for boundary in boundaries:
            for offset in range(-10, 11):
                day = boundary + datetime.timedelta(days=offset)
                if day < datetime.date(1868, 10, 23) or day > datetime.date.today():
                    continue
                with self.subTest(day=day.isoformat()):
                    text = wareki.to_wareki(day.year, day.month, day.day)
                    era, year, month, mday = parse_text(text)
                    self.assertEqual(
                        wareki.from_wareki(era, year, month, mday),
                        (day.year, day.month, day.day),
                    )

    def test_round_trip_sampled_range(self):
        # {"責務":{"test_round_trip_sampled_range":"明治から今日までを一定の間隔で往復させ、元の日付に戻ることを確かめる"},"処理":["1868-10-23 から今日まで 97 日おきに変換する","to_wareki の表記を from_wareki で西暦に戻す"],"引数":[],"戻り値":[],"副作用":{}}
        day = datetime.date(1868, 10, 23)
        today = datetime.date.today()
        while day <= today:
            with self.subTest(day=day.isoformat()):
                text = wareki.to_wareki(day.year, day.month, day.day)
                era, year, month, mday = parse_text(text)
                self.assertEqual(
                    wareki.from_wareki(era, year, month, mday),
                    (day.year, day.month, day.day),
                )
            day += datetime.timedelta(days=97)

    def test_leap_day_round_trip(self):
        # {"責務":{"test_leap_day_round_trip":"閏日の往復を確かめる"},"処理":["閏日の表記を from_wareki で西暦に戻す"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(wareki.from_wareki("令和", 2, 2, 29), (2020, 2, 29))
        self.assertEqual(wareki.from_wareki("平成", 12, 2, 29), (2000, 2, 29))


if __name__ == "__main__":
    unittest.main()
