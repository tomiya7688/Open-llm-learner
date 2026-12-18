# 判断: 純粋関数。副作用なし。
# neo_download_progress_text_u9123（U9123）の試験。

import unittest

from neo_download_progress_text_u9123 import neo_download_progress_text_u9123

_MB = 1024 * 1024


class TestNeoDownloadProgressTextU9123(unittest.TestCase):
    # 正常系: 割合と MB を小数 1 桁で並べる
    def test_half_done(self):
        self.assertEqual(
            neo_download_progress_text_u9123(1 * _MB, 2 * _MB),
            "50.0%（1.0 MB / 2.0 MB）",
        )

    # 境界: 0 と全部受信（受信 = 全体）
    def test_zero_and_complete(self):
        self.assertEqual(neo_download_progress_text_u9123(0, 1), "0.0%（0.0 MB / 0.0 MB）")
        self.assertEqual(neo_download_progress_text_u9123(_MB, _MB), "100.0%（1.0 MB / 1.0 MB）")

    # エラー: 受信が全体を超える、受信が負、全体が 0 は ValueError
    def test_value_errors(self):
        with self.assertRaises(ValueError):
            neo_download_progress_text_u9123(_MB + 1, _MB)
        with self.assertRaises(ValueError):
            neo_download_progress_text_u9123(-1, _MB)
        with self.assertRaises(ValueError):
            neo_download_progress_text_u9123(0, 0)

    # 型エラー: int 以外と bool は TypeError
    def test_type_errors(self):
        with self.assertRaises(TypeError):
            neo_download_progress_text_u9123(1.0, _MB)
        with self.assertRaises(TypeError):
            neo_download_progress_text_u9123(True, _MB)
        with self.assertRaises(TypeError):
            neo_download_progress_text_u9123(0, "1")


if __name__ == "__main__":
    unittest.main()
