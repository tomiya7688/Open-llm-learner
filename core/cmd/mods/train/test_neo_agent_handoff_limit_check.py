import unittest

from neo_agent_handoff_limit_check import neo_agent_handoff_limit_check


class NeoAgentHandoffLimitCheckTest(unittest.TestCase):
    # 正常系: 文字数が上限以下なら ok になることを確認する

    def test_ok_when_within_limit(self):
        self.assertEqual(neo_agent_handoff_limit_check(0, 1), {"ok": True, "problems": []})
        self.assertEqual(neo_agent_handoff_limit_check(100, 100), {"ok": True, "problems": []})

    # 拒否系: 上限を超えたら問題として返す

    def test_problem_when_over_limit(self):
        self.assertEqual(
            neo_agent_handoff_limit_check(101, 100),
            {"ok": False, "problems": ["引き継ぎの文字数が上限を超えている"]},
        )

    # 範囲外: 文字数が負、上限が 0 以下は ValueError にする

    def test_range_errors_raise_value_error(self):
        with self.assertRaises(ValueError):
            neo_agent_handoff_limit_check(-1, 10)
        with self.assertRaises(ValueError):
            neo_agent_handoff_limit_check(0, 0)

    # 型エラー: int 以外（bool を含む）は TypeError にする

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_agent_handoff_limit_check(True, 10)
        with self.assertRaises(TypeError):
            neo_agent_handoff_limit_check(5, "10")
        with self.assertRaises(TypeError):
            neo_agent_handoff_limit_check(5, 10.0)


if __name__ == "__main__":
    unittest.main()
