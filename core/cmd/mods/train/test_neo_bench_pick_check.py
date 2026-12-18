import unittest

from neo_bench_pick_check import neo_bench_pick_check


class NeoBenchPickCheckTest(unittest.TestCase):
    # 正常系: 課題数が 1 以上かどうかを確認する

    def test_one_or_more_is_ok(self):
        self.assertEqual(neo_bench_pick_check(1), {"ok": True, "problems": []})
        self.assertEqual(neo_bench_pick_check(50), {"ok": True, "problems": []})

    def test_zero_is_no_task(self):
        self.assertEqual(
            neo_bench_pick_check(0), {"ok": False, "problems": ["評価の課題がない"]}
        )

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_bench_pick_check(-1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_bench_pick_check(True)
        with self.assertRaises(TypeError):
            neo_bench_pick_check(2.0)


if __name__ == "__main__":
    unittest.main()
