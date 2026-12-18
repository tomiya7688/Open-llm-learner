# 判断: 純粋関数。副作用なし。
# neo_download_speed_text（U9124）の試験。

import unittest

from neo_download_speed_text import neo_download_speed_text

_MB = 1024 * 1024


class TestNeoDownloadSpeedText(unittest.TestCase):
    # 正常系: 1024 倍基準で小数 1 桁
    def test_formats_mb_per_sec(self):
        self.assertEqual(neo_download_speed_text(1.5 * _MB), "1.5 MB/s")

    # 境界: 0 は 0.0 MB/s、int も数として受ける
    def test_zero_and_int(self):
        self.assertEqual(neo_download_speed_text(0.0), "0.0 MB/s")
        self.assertEqual(neo_download_speed_text(_MB), "1.0 MB/s")

    # 丸め: 小数 1 桁に丸める
    def test_rounds_to_one_decimal(self):
        self.assertEqual(neo_download_speed_text(2.25 * _MB), "2.2 MB/s")

    # エラー: 負・無限大・NaN は ValueError
    def test_value_errors(self):
        for bad in (-1.0, float("inf"), float("nan")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    neo_download_speed_text(bad)

    # 型エラー: 数以外と bool は TypeError
    def test_type_errors(self):
        for bad in ("1.0", None, True):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError):
                    neo_download_speed_text(bad)


if __name__ == "__main__":
    unittest.main()
