import unittest

from neo_agent_role_name_check import neo_agent_role_name_check


class NeoAgentRoleNameCheckTest(unittest.TestCase):
    # 正常系: 命名規則に合う役割名を確認する

    def test_accepts_valid_names(self):
        self.assertEqual(neo_agent_role_name_check("reviewer"), {"ok": True, "problems": []})
        self.assertEqual(neo_agent_role_name_check("A"), {"ok": True, "problems": []})
        self.assertEqual(neo_agent_role_name_check("a_b-1"), {"ok": True, "problems": []})
        self.assertEqual(neo_agent_role_name_check("a" * 32), {"ok": True, "problems": []})

    # 拒否系: 命名規則に合わない名前と型違いを確認する

    def test_rejects_invalid_names(self):
        self.assertFalse(neo_agent_role_name_check("")["ok"])
        self.assertFalse(neo_agent_role_name_check("1agent")["ok"])
        self.assertFalse(neo_agent_role_name_check("_agent")["ok"])
        self.assertFalse(neo_agent_role_name_check("役割")["ok"])
        self.assertFalse(neo_agent_role_name_check("a b")["ok"])
        self.assertFalse(neo_agent_role_name_check("a" * 33)["ok"])
        self.assertEqual(len(neo_agent_role_name_check("a b")["problems"]), 1)

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_agent_role_name_check(None)
        with self.assertRaises(TypeError):
            neo_agent_role_name_check(1)


if __name__ == "__main__":
    unittest.main()
