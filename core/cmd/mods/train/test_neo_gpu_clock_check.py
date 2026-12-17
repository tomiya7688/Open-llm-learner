import unittest

from neo_gpu_clock_check import gpu_clock_check


class GpuClockCheckTest(unittest.TestCase):
    # 正常系: 範囲内のクロックが 3 桁区切りの表示になることを確認する

    def test_normal_clock_text(self):
        self.assertEqual(
            gpu_clock_check(1800),
            {"ok": True, "problems": [], "text": "1,800 MHz"},
        )

    def test_separator_only_above_thousand(self):
        self.assertEqual(gpu_clock_check(999)["text"], "999 MHz")
        self.assertEqual(gpu_clock_check(1000)["text"], "1,000 MHz")

    # 境界値: 範囲の両端は含み、その外側は problems にする

    def test_range_ends_are_inclusive(self):
        self.assertEqual(gpu_clock_check(100)["text"], "100 MHz")
        self.assertEqual(gpu_clock_check(5000)["text"], "5,000 MHz")

    def test_out_of_range_returns_problems(self):
        for mhz in (99, 5001, -1):
            result = gpu_clock_check(mhz)
            self.assertFalse(result["ok"])
            self.assertEqual(result["text"], "")
            self.assertEqual(len(result["problems"]), 1)

    def test_large_value_in_range_has_separator(self):
        self.assertEqual(gpu_clock_check(4999)["text"], "4,999 MHz")

    def test_text_ends_with_mhz_unit(self):
        self.assertTrue(gpu_clock_check(1500)["text"].endswith(" MHz"))

    def test_problem_message_shows_range(self):
        message = gpu_clock_check(6000)["problems"][0]
        self.assertIn("100", message)
        self.assertIn("5000", message)

    # 型エラー系: int 以外（float、str、bool）は TypeError にする

    def test_rejects_wrong_types(self):
        for mhz in (1800.0, "1800", True, None):
            with self.assertRaises(TypeError):
                gpu_clock_check(mhz)


if __name__ == "__main__":
    unittest.main()
