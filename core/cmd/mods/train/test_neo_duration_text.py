import unittest

from neo_duration_text import duration_text


class DurationTextTest(unittest.TestCase):
    # 正常系: 時間・分・秒の組み合わせごとの表示を確認する

    def test_hours_and_minutes(self):
        self.assertEqual(duration_text(3720), "1 時間 2 分")

    def test_seconds_only(self):
        self.assertEqual(duration_text(45), "45 秒")

    def test_minutes_only(self):
        self.assertEqual(duration_text(180), "3 分")

    def test_all_units_are_shown_when_nonzero(self):
        self.assertEqual(duration_text(3661), "1 時間 1 分 1 秒")

    # 境界値: 0 秒と単位が切り替わる直前後を確認する

    def test_zero_seconds(self):
        self.assertEqual(duration_text(0), "0 秒")

    def test_unit_boundaries(self):
        self.assertEqual(duration_text(59), "59 秒")
        self.assertEqual(duration_text(60), "1 分")
        self.assertEqual(duration_text(3600), "1 時間")

    # 拒否系: 負数、型違い、bool を確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            duration_text(-1)

    def test_rejects_float_str_and_bool(self):
        with self.assertRaises(TypeError):
            duration_text(1.5)
        with self.assertRaises(TypeError):
            duration_text("60")
        with self.assertRaises(TypeError):
            duration_text(True)


if __name__ == "__main__":
    unittest.main()
