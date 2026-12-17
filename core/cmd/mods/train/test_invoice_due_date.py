# invoice_due_date（U5314）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"支払期日の計算、週末の繰り下げ、拒否する入力、表示の形を試験する"}}
import unittest

from invoice_due_date import invoice_due_date, invoice_due_label


class InvoiceDueDateTest(unittest.TestCase):
    # {"責務":{"InvoiceDueDateTest":"invoice_due_date の計算結果と拒否する入力を試験する"}}

    # 試験名: 同じ日の月数先になり、平日ならそのまま
    def test_same_day_after_months_on_weekday(self):
        # 2026-11-10（火）の 3 か月後は 2027-02-10（水）で、平日なので日付は動かない
        self.assertEqual(invoice_due_date("2026-11-10", 3), "2027-02-10")

    # 試験名: 土曜になる時は翌週の月曜に、日曜になる時は翌日の月曜にする
    def test_weekend_moves_to_monday(self):
        # 2026-01-07（水）→ 2026-02-07（土）→ 2026-02-09（月）
        self.assertEqual(invoice_due_date("2026-01-07", 1), "2026-02-09")
        # 2026-01-15（木）→ 2026-02-15（日）→ 2026-02-16（月）
        self.assertEqual(invoice_due_date("2026-01-15", 1), "2026-02-16")

    # 試験名: 年をまたいでも正しく、締め日は 28 日までで月数は 1〜3 の範囲
    def test_year_rollover_and_range_limits(self):
        # 2026-12-28（月）の 1 か月後は 2027-01-28（木）
        self.assertEqual(invoice_due_date("2026-12-28", 1), "2027-01-28")
        with self.assertRaises(ValueError):
            invoice_due_date("2026-01-29", 1)
        with self.assertRaises(ValueError):
            invoice_due_date("2026-01-00", 1)
        with self.assertRaises(ValueError):
            invoice_due_date("2026-01-07", 0)
        with self.assertRaises(ValueError):
            invoice_due_date("2026-01-07", 4)

    # 試験名: 日付の形式が不正、存在しない日付、整数でない月数は ValueError
    def test_rejects_bad_date_and_months(self):
        with self.assertRaises(ValueError):
            invoice_due_date("2026/01/07", 1)
        with self.assertRaises(ValueError):
            invoice_due_date("2026-02-30", 1)
        with self.assertRaises(ValueError):
            invoice_due_date("2026-01-07", 1.5)
        with self.assertRaises(ValueError):
            invoice_due_date("2026-01-07", True)

    # 試験名: 表示は「支払期日 YYYY-MM-DD」の形になり、不正な日付は ValueError
    def test_label_shows_due_date(self):
        due = invoice_due_date("2026-01-07", 1)
        self.assertIsInstance(due, str)
        self.assertEqual(invoice_due_label(due), "支払期日 2026-02-09")
        with self.assertRaises(ValueError):
            invoice_due_label("2026-02-30")
