import unittest

from neo_bench_tasks_check import neo_bench_tasks_check


class NeoBenchTasksCheckTest(unittest.TestCase):
    # 正常系: 空でなく重複の無い一覧は ok になる

    def test_unique_tasks_are_ok(self):
        self.assertEqual(neo_bench_tasks_check(["qa", "math"]), {"ok": True, "problems": []})

    def test_single_task_is_ok(self):
        self.assertEqual(neo_bench_tasks_check(["qa"]), {"ok": True, "problems": []})

    # 境界: 空と重複はそれぞれ problems に理由が入る

    def test_empty_list_reports_problem(self):
        result = neo_bench_tasks_check([])
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["課題が空"])

    def test_duplicate_reports_problem(self):
        result = neo_bench_tasks_check(["qa", "qa"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["課題に重複がある"])

    # 型エラー: 一覧や要素の型が違う時は TypeError

    def test_rejects_non_list(self):
        with self.assertRaises(TypeError):
            neo_bench_tasks_check("qa")
        with self.assertRaises(TypeError):
            neo_bench_tasks_check(None)

    def test_rejects_non_str_element(self):
        with self.assertRaises(TypeError):
            neo_bench_tasks_check(["qa", 1])


if __name__ == "__main__":
    unittest.main()
