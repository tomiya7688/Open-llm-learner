import unittest

from neo_retention_summary_text import retention_summary_text


class RetentionSummaryTextTest(unittest.TestCase):
    # 正常系: 件数と各単位の表示を確認する

    def test_three_files_with_gigabytes(self):
        self.assertEqual(retention_summary_text(3, 1342177280), "3 件・1.25 GB")

    def test_zero_files_and_zero_bytes(self):
        self.assertEqual(retention_summary_text(0, 0), "0 件・0 B")

    def test_bytes_below_one_kilobyte(self):
        self.assertEqual(retention_summary_text(1, 1023), "1 件・1023 B")

    def test_exactly_one_kilobyte(self):
        self.assertEqual(retention_summary_text(2, 1024), "2 件・1 KB")

    def test_fractional_kilobytes_drop_trailing_zero(self):
        self.assertEqual(retention_summary_text(5, 1536), "5 件・1.5 KB")

    def test_exactly_one_megabyte(self):
        self.assertEqual(retention_summary_text(4, 1048576), "4 件・1 MB")

    def test_two_gigabytes(self):
        self.assertEqual(retention_summary_text(7, 2 * 1024**3), "7 件・2 GB")

    def test_one_terabyte(self):
        self.assertEqual(retention_summary_text(1, 1024**4), "1 件・1 TB")

    # 拒否系: 負の値と型違いを確認する

    def test_rejects_negative_count(self):
        with self.assertRaises(ValueError):
            retention_summary_text(-1, 0)

    def test_rejects_negative_bytes(self):
        with self.assertRaises(ValueError):
            retention_summary_text(1, -1)

    def test_rejects_bool_count(self):
        with self.assertRaises(TypeError):
            retention_summary_text(True, 0)

    def test_rejects_bool_bytes(self):
        with self.assertRaises(TypeError):
            retention_summary_text(1, False)

    def test_rejects_float_count(self):
        with self.assertRaises(TypeError):
            retention_summary_text(1.0, 0)

    def test_rejects_str_bytes(self):
        with self.assertRaises(TypeError):
            retention_summary_text(1, "1")

    def test_rejects_none_count(self):
        with self.assertRaises(TypeError):
            retention_summary_text(None, 0)

    def test_rejects_float_bytes(self):
        with self.assertRaises(TypeError):
            retention_summary_text(1, 2.5)
