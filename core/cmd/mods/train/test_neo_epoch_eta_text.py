import unittest

from neo_epoch_eta_text import neo_epoch_eta_text


class NeoEpochEtaTextTest(unittest.TestCase):
    # 正常系: 時間と分の表示を確認する

    def test_hours_and_minutes(self):
        self.assertEqual(neo_epoch_eta_text(13, 10.0), "約 2 時間 10 分")

    def test_minutes_only(self):
        self.assertEqual(neo_epoch_eta_text(5, 2.0), "約 10 分")

    def test_hours_only(self):
        self.assertEqual(neo_epoch_eta_text(3, 40.0), "約 2 時間")

    def test_zero_epochs(self):
        self.assertEqual(neo_epoch_eta_text(0, 30.0), "約 0 分")

    def test_rounds_half_up_to_minute(self):
        self.assertEqual(neo_epoch_eta_text(1, 0.5), "約 1 分")

    def test_rounds_down_below_half(self):
        self.assertEqual(neo_epoch_eta_text(1, 0.4), "約 0 分")

    def test_int_minutes_per_epoch_accepted(self):
        self.assertEqual(neo_epoch_eta_text(2, 60), "約 2 時間")

    def test_large_value(self):
        self.assertEqual(neo_epoch_eta_text(100, 1.5), "約 2 時間 30 分")

    # 拒否系: 範囲外と型違い（bool を含む）を確認する

    def test_negative_epochs_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_epoch_eta_text(-1, 10.0)

    def test_zero_minutes_per_epoch_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_epoch_eta_text(1, 0.0)

    def test_negative_minutes_per_epoch_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_epoch_eta_text(1, -2.0)

    def test_inf_minutes_per_epoch_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_epoch_eta_text(1, float("inf"))

    def test_nan_minutes_per_epoch_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_epoch_eta_text(1, float("nan"))

    def test_float_epochs_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_epoch_eta_text(1.0, 10.0)

    def test_bool_epochs_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_epoch_eta_text(True, 10.0)

    def test_bool_minutes_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_epoch_eta_text(1, True)

    def test_str_minutes_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_epoch_eta_text(1, "10")


if __name__ == "__main__":
    unittest.main()
