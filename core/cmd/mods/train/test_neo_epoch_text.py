# neo_epoch_text の試験。正常系と拒否系を unittest で確かめる。
import datetime
import unittest

from neo_epoch_text import utc_text


class UtcTextTest(unittest.TestCase):
    # 正常系: UTC の日時文字列の形と、秒未満の切り捨て

    def test_formats_known_epoch(self):
        # 2026-12-17 10:00 UTC に当たる UNIX 秒を文字列にすること
        epoch = int(datetime.datetime(2026, 12, 17, 10, 0, tzinfo=datetime.timezone.utc).timestamp())
        self.assertEqual(utc_text(epoch), "2026-12-17 10:00 UTC")

    def test_epoch_zero_is_start_of_unix_time(self):
        # 0 は 1970-01-01 00:00 UTC
        self.assertEqual(utc_text(0), "1970-01-01 00:00 UTC")

    # 拒否系: 負の値・範囲外・型違い（bool を含む）を拒否すること

    def test_rejects_negative(self):
        # 負の値は ValueError
        with self.assertRaises(ValueError):
            utc_text(-1)

    def test_rejects_out_of_range(self):
        # 年が 9999 を超える値は ValueError
        with self.assertRaises(ValueError):
            utc_text(10**15)

    def test_rejects_bool(self):
        # bool は数値として扱わず TypeError
        with self.assertRaises(TypeError):
            utc_text(True)


if __name__ == "__main__":
    unittest.main()
