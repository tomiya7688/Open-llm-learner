import unittest

from neo_minutes_text_u8902 import neo_minutes_text_u8902


class NeoMinutesTextTest(unittest.TestCase):
    # 正常系: 分と時間分の表示を確認する

    def test_shows_minutes_under_hour(self):
        self.assertEqual(neo_minutes_text_u8902(45), "45 分")

    def test_shows_hours_and_minutes(self):
        self.assertEqual(neo_minutes_text_u8902(135), "2 時間 15 分")

    # 境界系: 0 と 59、60 の切り替えを確認する

    def test_boundaries(self):
        self.assertEqual(neo_minutes_text_u8902(0), "0 分")
        self.assertEqual(neo_minutes_text_u8902(59), "59 分")
        self.assertEqual(neo_minutes_text_u8902(60), "1 時間 0 分")

    def test_negative_rejected(self):
        with self.assertRaises(ValueError):
            neo_minutes_text_u8902(-1)

    # 型系: float と bool は TypeError にする

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_minutes_text_u8902(True)
        with self.assertRaises(TypeError):
            neo_minutes_text_u8902(1.0)


if __name__ == "__main__":
    unittest.main()
