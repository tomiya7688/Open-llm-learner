import unittest

from neo_download_progress_text import neo_download_progress_text


GB = 1024**3
MB = 1024**2


class NeoDownloadProgressTextTest(unittest.TestCase):
    # 正常系: 割合と単位つきのサイズ表示を確認する

    def test_zero_progress(self):
        self.assertEqual(neo_download_progress_text(0, 1), "0%（0 B / 1 B）")

    def test_half_in_bytes(self):
        self.assertEqual(neo_download_progress_text(1, 2), "50%（1 B / 2 B）")

    def test_quarter_in_gb(self):
        self.assertEqual(neo_download_progress_text(GB, 4 * GB), "25%（1.0 GB / 4.0 GB）")

    def test_percent_is_floored(self):
        self.assertEqual(neo_download_progress_text(1, 3), "33%（1 B / 3 B）")

    def test_completed_shows_100(self):
        self.assertEqual(neo_download_progress_text(3 * MB, 3 * MB), "100%（3.0 MB / 3.0 MB）")

    def test_kb_unit_is_used(self):
        self.assertEqual(neo_download_progress_text(1023, 1024), "99%（1023 B / 1.0 KB）")

    def test_fractional_gb_is_one_decimal(self):
        self.assertEqual(neo_download_progress_text(3 * GB // 2, 3 * GB), "50%（1.5 GB / 3.0 GB）")

    def test_returns_str(self):
        self.assertIsInstance(neo_download_progress_text(5, 10), str)

    # 拒否系: 範囲外と型違いを確認する

    def test_zero_total_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_download_progress_text(0, 0)

    def test_negative_done_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_download_progress_text(-1, 10)

    def test_done_over_total_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_download_progress_text(11, 10)

    def test_negative_total_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_download_progress_text(0, -5)

    def test_float_done_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_download_progress_text(1.0, 10)

    def test_bool_total_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_download_progress_text(0, True)

    def test_none_done_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_download_progress_text(None, 10)

    def test_str_total_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_download_progress_text(1, "10")


if __name__ == "__main__":
    unittest.main()
