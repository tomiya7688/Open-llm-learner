import unittest

from neo_agent_scope_list_check import neo_agent_scope_list_check


class NeoAgentScopeListCheckTest(unittest.TestCase):
    # 正常系: 空でなく重複が無い一覧は ok になることを確認する

    def test_ok_when_unique_and_not_empty(self):
        self.assertEqual(neo_agent_scope_list_check(["read"]), {"ok": True, "problems": []})
        self.assertEqual(
            neo_agent_scope_list_check(["read", "write"]),
            {"ok": True, "problems": []},
        )

    # 拒否系: 空や重複は problems で返すことを確認する

    def test_problem_when_empty(self):
        result = neo_agent_scope_list_check([])
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["許可の一覧が空"])

    def test_problem_when_duplicated(self):
        result = neo_agent_scope_list_check(["read", "read"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["許可の重複がある"])

    # 型エラー: list 以外と str 以外の要素は TypeError にする

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_agent_scope_list_check("read")
        with self.assertRaises(TypeError):
            neo_agent_scope_list_check(["read", 1])
        with self.assertRaises(TypeError):
            neo_agent_scope_list_check([True])


if __name__ == "__main__":
    unittest.main()
