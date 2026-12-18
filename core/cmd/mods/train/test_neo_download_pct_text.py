import unittest

from neo_download_pct_text import neo_download_pct_text


class NeoDownloadPctTextTest(unittest.TestCase):
    # 正常系: 整数切捨てと上限 100 を確認する

    def test_truncates_percent(self):
        self.assertEqual(neo_download_pct_text(1, 3), "33%")
        self.assertEqual(neo_download_pct_text(50, 100), "50%")

    def test_caps_at_100(self):
        self.assertEqual(neo_download_pct_text(200, 100), "100%")
        self.assertEqual(neo_download_pct_text(100, 100), "100%")

    def test_zero_done(self):
        self.assertEqual(neo_download_pct_text(0, 10), "0%")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_download_pct_text(-1, 10)
        with self.assertRaises(ValueError):
            neo_download_pct_text(0, 0)

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            neo_download_pct_text(True, 10)
        with self.assertRaises(TypeError):
            neo_download_pct_text(5, 10.0)


if __name__ == "__main__":
    unittest.main()
