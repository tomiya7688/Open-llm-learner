import unittest

from neo_agent_memory_check import neo_agent_memory_check


class NeoAgentMemoryCheckTest(unittest.TestCase):
    # 正常系: 件数が上限以下なら ok になることを確認する

    def test_ok_when_within_limit(self):
        self.assertEqual(neo_agent_memory_check(0, 1), {"ok": True, "problems": []})
        self.assertEqual(neo_agent_memory_check(5, 5), {"ok": True, "problems": []})
        self.assertEqual(neo_agent_memory_check(3, 10), {"ok": True, "problems": []})

    # 拒否系: 上限超過は problems で返し、範囲外と型違いは例外にする

    def test_problem_when_over_limit(self):
        self.assertEqual(
            neo_agent_memory_check(6, 5),
            {"ok": False, "problems": ["記憶の上限を超えた"]},
        )

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_agent_memory_check(-1, 5)
        with self.assertRaises(ValueError):
            neo_agent_memory_check(1, 0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_agent_memory_check(True, 5)
        with self.assertRaises(TypeError):
            neo_agent_memory_check(1, False)
        with self.assertRaises(TypeError):
            neo_agent_memory_check(1.0, 5)


if __name__ == "__main__":
    unittest.main()
