import unittest

from neo_agent_cost_guard_check import neo_agent_cost_guard_check


class NeoAgentCostGuardCheckTest(unittest.TestCase):
    # 正常系: 見込みの費用が上限以下なら ok

    def test_ok_below_limit(self):
        self.assertEqual(neo_agent_cost_guard_check(1.5, 3.0), {"ok": True, "problems": []})

    def test_ok_zero_cost(self):
        self.assertEqual(neo_agent_cost_guard_check(0.0, 3.0), {"ok": True, "problems": []})

    # 境界: 同じ額は ok、わずかに超えると問題

    def test_ok_at_limit(self):
        self.assertEqual(neo_agent_cost_guard_check(3.0, 3.0), {"ok": True, "problems": []})

    def test_reports_just_over_limit(self):
        self.assertEqual(
            neo_agent_cost_guard_check(3.01, 3.0),
            {"ok": False, "problems": ["見込みの費用が上限超え"]},
        )

    def test_int_values_accepted(self):
        self.assertEqual(neo_agent_cost_guard_check(2, 5), {"ok": True, "problems": []})

    # 例外系: NaN と負は ValueError

    def test_nan_cost_raises(self):
        with self.assertRaises(ValueError):
            neo_agent_cost_guard_check(float("nan"), 3.0)

    def test_negative_limit_raises(self):
        with self.assertRaises(ValueError):
            neo_agent_cost_guard_check(1.0, -0.1)

    # 例外系: 型違いは TypeError（bool と文字列を含む）

    def test_bool_cost_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_cost_guard_check(True, 3.0)

    def test_str_limit_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_cost_guard_check(1.0, "3")


if __name__ == "__main__":
    unittest.main()
