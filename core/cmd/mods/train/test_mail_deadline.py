#!/usr/bin/env python3
# 郵送の締切日の逆算の試験（U4409）。日数のさかのぼり、月や年をまたぐ計算、不正な入力の ValueError を確かめる。
# {"責務":{"MailDeadlineTest":"latest_mail_date の振る舞いを確かめる"},
#  "処理":["到着希望日から日数分さかのぼることを確かめる","月と年をまたぐ計算を確かめる","不正な入力で ValueError になることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mail_deadline  # noqa: E402


class MailDeadlineTest(unittest.TestCase):
    # {"責務":{"MailDeadlineTest":"郵送の締切日の逆算を試験する"},"処理":["さかのぼり・またぎ・不正入力を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_到着希望日から日数分さかのぼる(self):
        # {"責務":{"test_到着希望日から日数分さかのぼる":"到着希望日から日数を引いた日付になることを確かめる"},"処理":["3 日前と 0 日の場合を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(mail_deadline.latest_mail_date("2026-03-10", 3), "2026-03-07")
        self.assertEqual(mail_deadline.latest_mail_date("2026-03-10", 0), "2026-03-10")

    def test_月と年をまたぐ時も暦の日で数える(self):
        # {"責務":{"test_月と年をまたぐ時も暦の日で数える":"月末・年末をまたぐ計算を確かめる"},"処理":["1 月 2 日の 3 日前が前年の 12 月 30 日になることを確かめる","3 月 1 日の 1 日前が 2 月の末日になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(mail_deadline.latest_mail_date("2026-01-02", 3), "2025-12-30")
        self.assertEqual(mail_deadline.latest_mail_date("2026-03-01", 1), "2026-02-28")

    def test_不正な入力はValueErrorにする(self):
        # {"責務":{"test_不正な入力はValueErrorにする":"書式違い・存在しない日付・不正な日数を拒否することを確かめる"},"処理":["存在しない日付を拒否する","書式違いを拒否する","負の日数・整数でない日数を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            mail_deadline.latest_mail_date("2026-02-30", 1)
        with self.assertRaises(ValueError):
            mail_deadline.latest_mail_date("2026/03/10", 1)
        with self.assertRaises(ValueError):
            mail_deadline.latest_mail_date("2026-03-10", -1)
        with self.assertRaises(ValueError):
            mail_deadline.latest_mail_date("2026-03-10", 1.5)
        with self.assertRaises(ValueError):
            mail_deadline.latest_mail_date("2026-03-10", True)


if __name__ == "__main__":
    unittest.main()
