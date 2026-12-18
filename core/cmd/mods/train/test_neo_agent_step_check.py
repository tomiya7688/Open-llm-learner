import unittest

from neo_agent_step_check import neo_agent_step_check


class NeoAgentStepCheckTest(unittest.TestCase):
    # 正常系: 上限との比較結果を確認する

    def test_zero_count_under_limit_is_ok(self):
        self.assertEqual(neo_agent_step_check(0, 1), {"ok": True, "problems": []})

    def test_count_below_limit_is_ok(self):
        self.assertEqual(neo_agent_step_check(4, 10), {"ok": True, "problems": []})

    def test_count_one_below_limit_is_ok(self):
        self.assertTrue(neo_agent_step_check(9, 10)["ok"])

    def test_count_equal_limit_is_limit_reached(self):
        self.assertEqual(neo_agent_step_check(10, 10), {"ok": False, "problems": ["上限到達"]})

    def test_count_above_limit_is_limit_reached(self):
        self.assertEqual(neo_agent_step_check(11, 10), {"ok": False, "problems": ["上限到達"]})

    def test_zero_count_zero_limit_boundary(self):
        self.assertEqual(neo_agent_step_check(0, 1)["problems"], [])

    def test_large_values(self):
        self.assertTrue(neo_agent_step_check(999999, 1000000)["ok"])

    def test_problems_is_list_of_str(self):
        result = neo_agent_step_check(5, 5)
        self.assertIsInstance(result["problems"], list)
        self.assertIsInstance(result["problems"][0], str)

    # 異常系: 範囲外と型違いを確認する

    def test_rejects_negative_count(self):
        with self.assertRaises(ValueError):
            neo_agent_step_check(-1, 5)

    def test_rejects_zero_limit(self):
        with self.assertRaises(ValueError):
            neo_agent_step_check(0, 0)

    def test_rejects_negative_limit(self):
        with self.assertRaises(ValueError):
            neo_agent_step_check(0, -3)

    def test_rejects_bool_count(self):
        with self.assertRaises(TypeError):
            neo_agent_step_check(True, 5)

    def test_rejects_bool_limit(self):
        with self.assertRaises(TypeError):
            neo_agent_step_check(1, False)

    def test_rejects_float_count(self):
        with self.assertRaises(TypeError):
            neo_agent_step_check(1.0, 5)

    def test_rejects_str_limit(self):
        with self.assertRaises(TypeError):
            neo_agent_step_check(1, "5")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_agent_step_check(None, 5)


if __name__ == "__main__":
    unittest.main()
