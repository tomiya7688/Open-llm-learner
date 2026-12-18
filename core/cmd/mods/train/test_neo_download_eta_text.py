import unittest

from neo_download_eta_text import neo_download_eta_text


class NeoDownloadEtaTextTest(unittest.TestCase):
    # 正常系: 切り上げと残りゼロを確認する

    def test_rounds_up_seconds(self):
        self.assertEqual(neo_download_eta_text(1000, 300.0), "あと約 4 秒")

    def test_exact_division(self):
        self.assertEqual(neo_download_eta_text(600, 200), "あと約 3 秒")

    def test_zero_remaining_is_zero_seconds(self):
        self.assertEqual(neo_download_eta_text(0, 1.5), "あと約 0 秒")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative_remaining(self):
        with self.assertRaises(ValueError):
            neo_download_eta_text(-1, 10.0)

    def test_rejects_zero_or_nonfinite_speed(self):
        with self.assertRaises(ValueError):
            neo_download_eta_text(10, 0.0)
        with self.assertRaises(ValueError):
            neo_download_eta_text(10, float("inf"))

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_download_eta_text(True, 10.0)
        with self.assertRaises(TypeError):
            neo_download_eta_text(10.0, 10.0)


if __name__ == "__main__":
    unittest.main()
