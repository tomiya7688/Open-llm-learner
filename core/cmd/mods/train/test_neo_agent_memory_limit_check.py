import unittest

from neo_agent_memory_limit_check import neo_agent_memory_limit_check


class NeoAgentMemoryLimitCheckTest(unittest.TestCase):
    # 正常系: 件数が上限以下なら ok になることを確認する

    def test_ok_when_within_limit(self):
        self.assertEqual(neo_agent_memory_limit_check(0, 1), {"ok": True, "problems": []})
        self.assertEqual(neo_agent_memory_limit_check(5, 5), {"ok": True, "problems": []})

    # 境界: 上限ちょうどは ok、一つ超えると問題になることを確認する

    def test_boundary_at_limit(self):
        self.assertTrue(neo_agent_memory_limit_check(10, 10)["ok"])
        self.assertEqual(
            neo_agent_memory_limit_check(11, 10),
            {"ok": False, "problems": ["記憶が多すぎる"]},
        )

    # 拒否系: 範囲外は ValueError にする

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_agent_memory_limit_check(-1, 5)
        with self.assertRaises(ValueError):
            neo_agent_memory_limit_check(1, 0)

    # 型エラー: int 以外（bool を含む）は TypeError にする

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_agent_memory_limit_check(True, 5)
        with self.assertRaises(TypeError):
            neo_agent_memory_limit_check(1, False)
        with self.assertRaises(TypeError):
            neo_agent_memory_limit_check("1", 5)


if __name__ == "__main__":
    unittest.main()
