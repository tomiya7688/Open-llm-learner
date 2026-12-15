# 家計の集計の試験（U3004）。CSV の収支が月と分類で正しく集計され、不備の行が行番号つきで外れることを確かめる。
# {"責務":{"module":"summarize_household の集計・不備の一覧・拒否を確かめる"},
#  "処理":["正しい CSV の月ごと・分類ごとの合計を確かめる","不備の行が一覧に入り、集計から外れることを確かめる","見出しの不足と入力の型の拒否を確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":{}}
import unittest

from household_summary import summarize_household

# 試験用の正しい CSV（見出しは 日付, 分類, 金額, 区分）
_HEADER = "日付,分類,金額,区分\n"


class HouseholdSummaryTest(unittest.TestCase):
    # 月ごと・分類ごとの合計と、不備の行の扱いを確かめる

    def test_monthly_and_category_totals(self):
        # 同じ月・同じ分類の収入と支出を別々に合計する
        csv_text = _HEADER + (
            "2026-01-05,食費,1000,支出\n"
            "2026-01-20,給与,250000,収入\n"
            "2026-01-25,食費,500,支出\n"
            "2026-02-01,給与,250000,収入\n"
        )
        result = summarize_household(csv_text)
        self.assertEqual(
            result["monthly"],
            [
                {"month": "2026-01", "income": 250000.0, "expense": 1500.0},
                {"month": "2026-02", "income": 250000.0, "expense": 0.0},
            ],
        )
        # 分類は昇順、金額は区分を問わず足す
        self.assertEqual(
            result["by_category"],
            [
                {"category": "給与", "total": 500000.0},
                {"category": "食費", "total": 1500.0},
            ],
        )
        self.assertEqual(result["problems"], [])

    def test_months_are_sorted_ascending(self):
        # 行の順序に関係なく、月を昇順に並べる
        csv_text = _HEADER + (
            "2026-03-01,A,1,収入\n"
            "2025-12-31,A,2,収入\n"
            "2026-01-01,A,3,収入\n"
        )
        months = [m["month"] for m in summarize_household(csv_text)["monthly"]]
        self.assertEqual(months, ["2025-12", "2026-01", "2026-03"])

    def test_bad_date_is_reported_and_excluded(self):
        # 日付の形が違う行は行番号つきで一覧に入り、集計から外れる
        csv_text = _HEADER + (
            "2026/01/05,食費,1000,支出\n"
            "2026-01-06,食費,200,支出\n"
        )
        result = summarize_household(csv_text)
        self.assertEqual(result["problems"], [{"line": 2, "reason": "日付の形が違います（YYYY-MM-DD）"}])
        self.assertEqual(result["monthly"], [{"month": "2026-01", "income": 0.0, "expense": 200.0}])

    def test_non_numeric_amount_and_bad_kind_are_reported(self):
        # 金額が数でない行と、区分が二つのどちらでもない行を不備にする
        csv_text = _HEADER + (
            "2026-01-01,食費,千円,支出\n"
            "2026-01-02,食費,300,その他\n"
            "2026-01-03,食費,400,支出\n"
        )
        result = summarize_household(csv_text)
        self.assertEqual(
            result["problems"],
            [
                {"line": 2, "reason": "金額が数ではありません"},
                {"line": 3, "reason": "区分が「収入」か「支出」ではありません"},
            ],
        )
        self.assertEqual(result["by_category"], [{"category": "食費", "total": 400.0}])

    def test_line_numbers_count_header_and_blank_lines(self):
        # 見出しを 1 行目とし、空行も行番号に数える
        csv_text = _HEADER + "\n" + "2026-13-01,食費,1,支出\n"
        result = summarize_household(csv_text)
        self.assertEqual(result["problems"], [{"line": 3, "reason": "日付の形が違います（YYYY-MM-DD）"}])
        self.assertEqual(result["monthly"], [])

    def test_short_row_and_empty_body(self):
        # 列が足りない行は不備、本文が無ければ空の集計になる
        result = summarize_household(_HEADER + "2026-01-01,食費\n")
        self.assertEqual(result["problems"][0]["line"], 2)
        self.assertEqual(result["monthly"], [])
        self.assertEqual(summarize_household(_HEADER), {"monthly": [], "by_category": [], "problems": []})

    def test_missing_header_column_is_rejected(self):
        # 必要な列が無い見出しは ValueError
        with self.assertRaises(ValueError):
            summarize_household("日付,分類,金額\n2026-01-01,食費,1\n")

    def test_non_string_input_is_rejected(self):
        # 文字列でない入力は ValueError
        for bad in (None, 123, "日付,分類,金額,区分\n".encode("utf-8"), ["日付"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    summarize_household(bad)

    def test_empty_input_has_no_header(self):
        # 空の文字列は見出しが無いので ValueError
        with self.assertRaises(ValueError):
            summarize_household("")


if __name__ == "__main__":
    unittest.main()
