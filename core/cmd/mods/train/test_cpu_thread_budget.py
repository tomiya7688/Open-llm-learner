# thread_count（cpu_thread_budget.py）の試験。標準ライブラリの unittest だけを使う。

# {"責務":{"CpuThreadBudgetTest":"thread_count の正常系（占有率・境界・端数）と異常系（型・範囲の誤り）を確かめる"},
#  "処理":["占有率 50%・100%・1% の結果を確かめる","最低 1 と最大コア数の境界を確かめる","端数が切り捨てられることを確かめる","不正な型・範囲で ValueError が出ることを確かめる"],
#  "補足":"試験は値を返すだけの純粋関数に対して行い、外部の資源には触れない。"}
import unittest

from cpu_thread_budget import thread_count


# {"責務":{"CpuThreadBudgetTest":"thread_count の振る舞いを試験するテストケースの集まり"},
#  "処理":["正常系のテストを並べる","異常系のテストを並べる"],
#  "副作用":"なし",
#  "エラー":"各テストの失敗は unittest が報告する"}
class CpuThreadBudgetTest(unittest.TestCase):
    # 占有率 50% は 8 コアの半分の 4 になる
    def test_half_of_cores(self):
        self.assertEqual(thread_count(8, 50), 4)

    # 占有率 100% は全コア数になる
    def test_full_cores(self):
        self.assertEqual(thread_count(8, 100), 8)

    # 占有率が小さく結果が 0 になる場合でも、最低 1 になる
    def test_minimum_is_one(self):
        self.assertEqual(thread_count(8, 1), 1)
        self.assertEqual(thread_count(1, 1), 1)

    # コア数 1 の時は、占有率が何%でも 1 になる
    def test_single_core_is_always_one(self):
        self.assertEqual(thread_count(1, 100), 1)
        self.assertEqual(thread_count(1, 50), 1)

    # 端数は切り捨てる（10 × 25% = 2.5 → 2）
    def test_fraction_is_floored(self):
        self.assertEqual(thread_count(10, 25), 2)
        self.assertEqual(thread_count(7, 50), 3)

    # 結果がコア数を超えないことを確かめる（占有率が 100 以下なので通常は超えない）
    def test_never_exceeds_total_cores(self):
        for cores in range(1, 33):
            for pct in range(1, 101):
                result = thread_count(cores, pct)
                self.assertGreaterEqual(result, 1)
                self.assertLessEqual(result, cores)

    # total_cores が int でない値は ValueError
    def test_total_cores_must_be_int(self):
        for bad in (4.0, "4", None):
            with self.assertRaises(ValueError):
                thread_count(bad, 50)

    # total_cores が bool の場合は ValueError
    def test_total_cores_rejects_bool(self):
        with self.assertRaises(ValueError):
            thread_count(True, 50)

    # total_cores が 1 未満の場合は ValueError
    def test_total_cores_must_be_at_least_one(self):
        with self.assertRaises(ValueError):
            thread_count(0, 50)
        with self.assertRaises(ValueError):
            thread_count(-2, 50)

    # percent が int でない、または bool の場合は ValueError
    def test_percent_must_be_int(self):
        for bad in (50.0, "50", None, True):
            with self.assertRaises(ValueError):
                thread_count(8, bad)

    # percent が 1 未満、または 100 超の場合は ValueError（境界の 0・101 を確かめる）
    def test_percent_range(self):
        with self.assertRaises(ValueError):
            thread_count(8, 0)
        with self.assertRaises(ValueError):
            thread_count(8, 101)


if __name__ == "__main__":
    unittest.main()
