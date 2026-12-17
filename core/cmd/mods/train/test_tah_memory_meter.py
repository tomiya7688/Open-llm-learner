# tah_memory_meter の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"最大 RSS の取得（Linux と Linux 以外）、measure の実行回数と戻り値、不正な入力を試験する"}}
import sys
import unittest
from unittest import mock

from tah_memory_meter import measure, peak_rss_mb


class TahMemoryMeterTest(unittest.TestCase):
    # {"責務":{"TahMemoryMeterTest":"peak_rss_mb と measure の正常・境界・不正の入力を試験する"}}

    # 正常な例: Linux では小数 1 桁の正の MB 値が返る
    def test_peak_rss_mb_is_positive_float_on_linux(self):
        if not sys.platform.startswith("linux"):
            self.skipTest("Linux 以外では None になる")
        value = peak_rss_mb()
        self.assertIsInstance(value, float)
        self.assertGreater(value, 0.0)
        self.assertEqual(value, round(value, 1))

    # 境界の例: Linux 以外の環境では例外にせず None を返す
    def test_peak_rss_mb_is_none_on_other_platform(self):
        with mock.patch.object(sys, "platform", "win32"):
            self.assertIsNone(peak_rss_mb())

    # 正常な例: measure は func を一度だけ実行し、結果と最大 RSS を返す
    def test_measure_runs_func_once_and_returns_result(self):
        calls = []

        def add(a, b):
            calls.append((a, b))
            return a + b

        out = measure(add, 2, 3)
        self.assertEqual(out["result"], 5)
        self.assertEqual(calls, [(2, 3)])
        self.assertIn("peak_rss_mb", out)

    # 境界の例: 引数なしの関数でも動き、Linux 以外では peak_rss_mb が None になる
    def test_measure_without_args_on_other_platform(self):
        with mock.patch.object(sys, "platform", "darwin"):
            out = measure(lambda: "ok")
        self.assertEqual(out, {"result": "ok", "peak_rss_mb": None})

    # 不正な例: 呼び出し可能でない値は TypeError
    def test_measure_rejects_non_callable(self):
        with self.assertRaises(TypeError):
            measure(123)


if __name__ == "__main__":
    unittest.main()
