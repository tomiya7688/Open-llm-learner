import unittest

from neo_agent_tool_arg_count_check import neo_agent_tool_arg_count_check


class NeoAgentToolArgCountCheckTest(unittest.TestCase):
    # 引数の数が上限以下なら ok、超えたら problems に入ることを確かめる
    def test_ok_when_count_within_limit(self):
        self.assertEqual(neo_agent_tool_arg_count_check(0, 1), {"ok": True, "problems": []})
        self.assertEqual(neo_agent_tool_arg_count_check(3, 3), {"ok": True, "problems": []})

    def test_problem_when_count_exceeds_limit(self):
        result = neo_agent_tool_arg_count_check(4, 3)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_rejects_negative_count_and_small_limit(self):
        with self.assertRaises(ValueError):
            neo_agent_tool_arg_count_check(-1, 3)
        with self.assertRaises(ValueError):
            neo_agent_tool_arg_count_check(0, 0)

    def test_rejects_wrong_type_and_bool(self):
        with self.assertRaises(TypeError):
            neo_agent_tool_arg_count_check("1", 3)
        with self.assertRaises(TypeError):
            neo_agent_tool_arg_count_check(1, True)


if __name__ == "__main__":
    unittest.main()
