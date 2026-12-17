import unittest

from neo_timestamp_text import timestamp_text


class TimestampTextTest(unittest.TestCase):
    # 正常系: 代表的な時刻が UTC の書式になることを確認する

    def test_epoch_zero(self):
        self.assertEqual(timestamp_text(0), "1970-01-01 00:00 UTC")

    def test_formats_known_moment(self):
        # 2026-12-17 09:05:00 UTC は 1797498300 秒（標準ライブラリで求めた値）
        self.assertEqual(timestamp_text(1797498300), "2026-12-17 09:05 UTC")

    # 境界: 秒は表示せず、分の切り替えで区切ることを確認する

    def test_seconds_are_not_shown(self):
        # 59 秒は同じ分として扱われ、表示は 00:00 のまま
        self.assertEqual(timestamp_text(59), "1970-01-01 00:00 UTC")

    def test_minute_boundary(self):
        self.assertEqual(timestamp_text(60), "1970-01-01 00:01 UTC")

    def test_day_boundary_rolls_over(self):
        self.assertEqual(timestamp_text(86400), "1970-01-02 00:00 UTC")

    # 値エラー: 負の値と表せない範囲を確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            timestamp_text(-1)

    def test_rejects_out_of_datetime_range(self):
        with self.assertRaises(ValueError):
            timestamp_text(10**18)

    # 型エラー: float・bool・文字列を確認する

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            timestamp_text(1.0)

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            timestamp_text(True)
        with self.assertRaises(TypeError):
            timestamp_text("0")


if __name__ == "__main__":
    unittest.main()
