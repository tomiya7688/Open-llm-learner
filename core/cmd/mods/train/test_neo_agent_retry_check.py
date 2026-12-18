import unittest

from neo_agent_retry_check import neo_agent_retry_check


class NeoAgentRetryCheckTest(unittest.TestCase):
    # 正常系: 再試行の回数が上限未満なら ok

    def test_ok_below_limit(self):
        self.assertEqual(neo_agent_retry_check(1, 3), {"ok": True, "problems": []})

    def test_ok_zero_retries(self):
        self.assertEqual(neo_agent_retry_check(0, 3), {"ok": True, "problems": []})

    # 境界: 上限に達したら問題になる（上限は未満のみ ok）

    def test_reports_at_limit(self):
        self.assertEqual(neo_agent_retry_check(3, 3), {"ok": False, "problems": ["再試行の上限"]})

    def test_limit_zero_is_already_at_limit(self):
        self.assertEqual(neo_agent_retry_check(0, 0), {"ok": False, "problems": ["再試行の上限"]})

    def test_reports_over_limit(self):
        self.assertEqual(neo_agent_retry_check(5, 3), {"ok": False, "problems": ["再試行の上限"]})

    # 例外系: 範囲外は ValueError

    def test_negative_count_raises(self):
        with self.assertRaises(ValueError):
            neo_agent_retry_check(-1, 3)

    def test_negative_limit_raises(self):
        with self.assertRaises(ValueError):
            neo_agent_retry_check(1, -1)

    # 例外系: 型違いは TypeError（bool を含む）

    def test_bool_count_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_retry_check(False, 3)

    def test_float_limit_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_retry_check(1, 3.0)


if __name__ == "__main__":
    unittest.main()
