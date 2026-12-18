import unittest

from neo_agent_memory_scope_check import neo_agent_memory_scope_check


class NeoAgentMemoryScopeCheckTest(unittest.TestCase):
    # 正常系: session・project・global は ok になることを確認する

    def test_ok_for_allowed_scopes(self):
        for scope in ["session", "project", "global"]:
            with self.subTest(scope=scope):
                self.assertEqual(neo_agent_memory_scope_check(scope), {"ok": True, "problems": []})

    # 拒否系: 範囲にない値は問題として返す（大文字や空白も含む）

    def test_problem_for_other_values(self):
        for scope in ["", "Global", "user", " session"]:
            with self.subTest(scope=scope):
                self.assertEqual(
                    neo_agent_memory_scope_check(scope),
                    {"ok": False, "problems": ["記憶の範囲が不正"]},
                )

    # 型エラー: str 以外は TypeError にする

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_agent_memory_scope_check(None)
        with self.assertRaises(TypeError):
            neo_agent_memory_scope_check(1)


if __name__ == "__main__":
    unittest.main()
