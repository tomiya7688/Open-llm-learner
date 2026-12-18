import unittest

from neo_seconds_short_text import neo_seconds_short_text


class NeoSecondsShortTextTest(unittest.TestCase):
    # 正常系: 秒と分秒の表示を確認する

    def test_shows_seconds_under_minute(self):
        self.assertEqual(neo_seconds_short_text(30), "30 秒")

    def test_shows_minutes_and_seconds(self):
        self.assertEqual(neo_seconds_short_text(125), "2 分 5 秒")

    # 境界系: 0 と 59、60 の切り替えを確認する

    def test_boundaries(self):
        self.assertEqual(neo_seconds_short_text(0), "0 秒")
        self.assertEqual(neo_seconds_short_text(59), "59 秒")
        self.assertEqual(neo_seconds_short_text(60), "1 分 0 秒")

    def test_negative_rejected(self):
        with self.assertRaises(ValueError):
            neo_seconds_short_text(-1)

    # 型系: float と bool は TypeError にする

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_seconds_short_text(False)
        with self.assertRaises(TypeError):
            neo_seconds_short_text(1.5)


if __name__ == "__main__":
    unittest.main()
