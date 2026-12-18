import unittest

from neo_bench_tasks_count_text import neo_bench_tasks_count_text


class NeoBenchTasksCountTextTest(unittest.TestCase):
    # 正常系: 件数を「課題 N 件」の形にする

    def test_formats_count(self):
        self.assertEqual(neo_bench_tasks_count_text(3), "課題 3 件")

    # 境界: 0 と大きな値

    def test_zero_and_large_values(self):
        self.assertEqual(neo_bench_tasks_count_text(0), "課題 0 件")
        self.assertEqual(neo_bench_tasks_count_text(1000), "課題 1000 件")

    # 拒否系: 負の数は ValueError

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_bench_tasks_count_text(-1)

    # 型エラー: int 以外（bool を含む）は TypeError

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            neo_bench_tasks_count_text("3")
        with self.assertRaises(TypeError):
            neo_bench_tasks_count_text(1.0)
        with self.assertRaises(TypeError):
            neo_bench_tasks_count_text(True)


if __name__ == "__main__":
    unittest.main()
