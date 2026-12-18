import unittest

from neo_generate_length_check import neo_generate_length_check


class NeoGenerateLengthCheckTest(unittest.TestCase):
    # 正常系: 上限内と上限超過を確認する

    def test_within_limit_is_ok(self):
        self.assertEqual(neo_generate_length_check(256, 1024), {"ok": True, "problems": []})

    def test_over_limit_reports_problem(self):
        self.assertEqual(
            neo_generate_length_check(2048, 1024),
            {"ok": False, "problems": ["生成長が上限超過"]},
        )

    # 範囲境界: 上限ちょうどは ok、最小値 1 も受け付ける

    def test_equal_to_limit_is_ok(self):
        self.assertTrue(neo_generate_length_check(1024, 1024)["ok"])

    def test_minimum_values_are_allowed(self):
        self.assertTrue(neo_generate_length_check(1, 1)["ok"])
        with self.assertRaises(ValueError):
            neo_generate_length_check(0, 1)
        with self.assertRaises(ValueError):
            neo_generate_length_check(1, 0)

    # 拒否系: 型違いを確認する

    def test_rejects_bool_and_float(self):
        with self.assertRaises(TypeError):
            neo_generate_length_check(True, 10)
        with self.assertRaises(TypeError):
            neo_generate_length_check(10.0, 10)
        with self.assertRaises(TypeError):
            neo_generate_length_check(10, "10")


if __name__ == "__main__":
    unittest.main()
