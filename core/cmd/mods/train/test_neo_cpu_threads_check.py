import unittest

from neo_cpu_threads_check import cpu_threads_check

BAD = {"ok": False, "problems": ["スレッド数が範囲外"]}


class CpuThreadsCheckTest(unittest.TestCase):
    # 正常系: 範囲内（両端を含む）の値を確認する

    def test_lower_bound_is_ok(self):
        self.assertEqual(cpu_threads_check(1), {"ok": True, "problems": []})

    def test_upper_bound_is_ok(self):
        self.assertEqual(cpu_threads_check(128), {"ok": True, "problems": []})

    def test_one_below_upper_bound_is_ok(self):
        self.assertEqual(cpu_threads_check(127), {"ok": True, "problems": []})

    def test_two_threads_is_ok(self):
        self.assertEqual(cpu_threads_check(2), {"ok": True, "problems": []})

    def test_eight_threads_is_ok(self):
        self.assertEqual(cpu_threads_check(8), {"ok": True, "problems": []})

    def test_sixteen_threads_is_ok(self):
        self.assertEqual(cpu_threads_check(16), {"ok": True, "problems": []})

    def test_sixty_four_threads_is_ok(self):
        self.assertEqual(cpu_threads_check(64), {"ok": True, "problems": []})

    def test_hundred_threads_is_ok(self):
        self.assertEqual(cpu_threads_check(100), {"ok": True, "problems": []})

    # 拒否系: 範囲外と型違いを確認する

    def test_zero_is_not_ok(self):
        self.assertEqual(cpu_threads_check(0), BAD)

    def test_negative_is_not_ok(self):
        self.assertEqual(cpu_threads_check(-1), BAD)

    def test_one_above_upper_bound_is_not_ok(self):
        self.assertEqual(cpu_threads_check(129), BAD)

    def test_large_value_is_not_ok(self):
        self.assertEqual(cpu_threads_check(1000), BAD)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            cpu_threads_check(True)

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            cpu_threads_check(4.0)

    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            cpu_threads_check("4")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            cpu_threads_check(None)
