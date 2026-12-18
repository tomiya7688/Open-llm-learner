import unittest

from neo_download_retry_label import neo_download_retry_label


class NeoDownloadRetryLabelTest(unittest.TestCase):
    # 正常系: 0 回と再試行の表示を確認する

    def test_zero_retries_is_first_try_success(self):
        self.assertEqual(neo_download_retry_label(0), "1 回目で成功")

    def test_retry_count_is_shown(self):
        self.assertEqual(neo_download_retry_label(1), "再試行 1 回目")
        self.assertEqual(neo_download_retry_label(3), "再試行 3 回目")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_download_retry_label(-1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_download_retry_label(False)
        with self.assertRaises(TypeError):
            neo_download_retry_label(1.0)


if __name__ == "__main__":
    unittest.main()
