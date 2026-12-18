import unittest

from neo_session_age_text import neo_session_age_text


class NeoSessionAgeTextTest(unittest.TestCase):
    # 正常系: 1 時間未満と 1 時間以上の表示を確認する

    def test_under_one_hour_shows_minutes_only(self):
        self.assertEqual(neo_session_age_text(0), "0 分")
        self.assertEqual(neo_session_age_text(59), "59 分")

    def test_one_hour_or_more_shows_hours_and_minutes(self):
        self.assertEqual(neo_session_age_text(60), "1 時間 0 分")
        self.assertEqual(neo_session_age_text(125), "2 時間 5 分")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_session_age_text(-1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_session_age_text(True)
        with self.assertRaises(TypeError):
            neo_session_age_text(1.0)


if __name__ == "__main__":
    unittest.main()
