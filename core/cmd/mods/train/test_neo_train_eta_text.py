import unittest

from neo_train_eta_text import neo_train_eta_text


class NeoTrainEtaTextTest(unittest.TestCase):
    # 正常系: 0 の完了表示と分の切り上げを確認する

    def test_zero_means_almost_done(self):
        self.assertEqual(neo_train_eta_text(0.0), "まもなく完了")

    def test_rounds_minutes_up(self):
        self.assertEqual(neo_train_eta_text(0.1), "残り約 1 分")
        self.assertEqual(neo_train_eta_text(4.0), "残り約 4 分")
        self.assertEqual(neo_train_eta_text(4.01), "残り約 5 分")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative_or_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_train_eta_text(-1.0)
        with self.assertRaises(ValueError):
            neo_train_eta_text(float("nan"))

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_train_eta_text(True)
        with self.assertRaises(TypeError):
            neo_train_eta_text("5")


if __name__ == "__main__":
    unittest.main()
