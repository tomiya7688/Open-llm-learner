import unittest

from neo_agent_step_limit_check import neo_agent_step_limit_check


class NeoAgentStepLimitCheckTest(unittest.TestCase):
    # 正常系: 手順数が上限以下なら ok

    def test_ok_below_limit(self):
        self.assertEqual(neo_agent_step_limit_check(3, 10), {"ok": True, "problems": []})

    def test_ok_at_limit(self):
        self.assertEqual(neo_agent_step_limit_check(10, 10), {"ok": True, "problems": []})

    # 拒否系: 上限超えは「手順の上限」を problems に入れる

    def test_reports_over_limit(self):
        self.assertEqual(neo_agent_step_limit_check(11, 10), {"ok": False, "problems": ["手順の上限"]})

    # 例外系: 範囲外と型違いを確認する

    def test_rejects_negative_steps(self):
        with self.assertRaises(ValueError):
            neo_agent_step_limit_check(-1, 10)

    def test_rejects_limit_below_one(self):
        with self.assertRaises(ValueError):
            neo_agent_step_limit_check(0, 0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_agent_step_limit_check(True, 10)
        with self.assertRaises(TypeError):
            neo_agent_step_limit_check(1, 2.0)


if __name__ == "__main__":
    unittest.main()
