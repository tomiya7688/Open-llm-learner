import unittest

from neo_cpu_threads_text import neo_cpu_threads_text


class NeoCpuThreadsTextTest(unittest.TestCase):
    # 正常系: 範囲内の境界値と代表値の表示を確認する

    def test_shows_thread_count_in_range(self):
        self.assertEqual(neo_cpu_threads_text(1), "CPU スレッド 1")
        self.assertEqual(neo_cpu_threads_text(8), "CPU スレッド 8")
        self.assertEqual(neo_cpu_threads_text(256), "CPU スレッド 256")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_cpu_threads_text(0)
        with self.assertRaises(ValueError):
            neo_cpu_threads_text(257)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_cpu_threads_text(True)
        with self.assertRaises(TypeError):
            neo_cpu_threads_text(8.0)


if __name__ == "__main__":
    unittest.main()
