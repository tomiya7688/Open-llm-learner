import unittest

from neo_context_len_check import neo_context_len_check


class NeoContextLenCheckTest(unittest.TestCase):
    # 正常系: 上限内と上限超過を確認する

    def test_within_limit_is_ok(self):
        self.assertEqual(neo_context_len_check(512, 4096), {"ok": True, "problems": []})

    def test_over_limit_reports_problem(self):
        self.assertEqual(
            neo_context_len_check(5000, 4096),
            {"ok": False, "problems": ["文脈が上限超過"]},
        )

    # 範囲境界: 上限ちょうどは ok、最小値 1 も受け付ける

    def test_equal_to_limit_is_ok(self):
        self.assertTrue(neo_context_len_check(4096, 4096)["ok"])

    def test_minimum_values_are_allowed(self):
        self.assertTrue(neo_context_len_check(1, 1)["ok"])
        with self.assertRaises(ValueError):
            neo_context_len_check(0, 1)
        with self.assertRaises(ValueError):
            neo_context_len_check(1, 0)

    # 拒否系: 型違いを確認する

    def test_rejects_bool_and_float(self):
        with self.assertRaises(TypeError):
            neo_context_len_check(True, 10)
        with self.assertRaises(TypeError):
            neo_context_len_check(10.0, 10)
        with self.assertRaises(TypeError):
            neo_context_len_check(10, False)


if __name__ == "__main__":
    unittest.main()
