import unittest

from neo_eta_hours_text import eta_hours_text


class EtaHoursTextTest(unittest.TestCase):
    # 正常系: 小数1桁の表示を確認する

    def test_shows_one_decimal_hours(self):
        self.assertEqual(eta_hours_text(2.5), "残り約 2.5 時間")
        self.assertEqual(eta_hours_text(3), "残り約 3.0 時間")

    def test_rounds_half_up_to_one_decimal(self):
        self.assertEqual(eta_hours_text(1.25), "残り約 1.3 時間")
        self.assertEqual(eta_hours_text(1.24), "残り約 1.2 時間")

    # 境界値: 0.1 時間（6 分）の前後を確認する

    def test_boundary_under_six_minutes(self):
        self.assertEqual(eta_hours_text(0), "残り 6 分未満")
        self.assertEqual(eta_hours_text(0.09), "残り 6 分未満")

    def test_boundary_at_one_tenth_hour(self):
        self.assertEqual(eta_hours_text(0.1), "残り約 0.1 時間")

    # 拒否系: 型違いと範囲外を確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            eta_hours_text(True)
        with self.assertRaises(TypeError):
            eta_hours_text("2")

    def test_rejects_negative_or_nonfinite(self):
        with self.assertRaises(ValueError):
            eta_hours_text(-0.5)
        with self.assertRaises(ValueError):
            eta_hours_text(float("nan"))
        with self.assertRaises(ValueError):
            eta_hours_text(float("inf"))


if __name__ == "__main__":
    unittest.main()
