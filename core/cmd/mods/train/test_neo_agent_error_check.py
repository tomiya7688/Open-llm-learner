# neo_agent_error_check（U9252）の試験。標準ライブラリの unittest だけを使う。
import unittest

from neo_agent_error_check import neo_agent_error_check


class NeoAgentErrorCheckTest(unittest.TestCase):
    # 一覧内の値は ok、一覧外の値は problems に入ることを試験する

    # 試験名: 4 種類の値は ok で problems が空
    def test_known_kinds_are_ok(self):
        for kind in ("timeout", "tool_error", "policy", "unknown"):
            with self.subTest(kind=kind):
                self.assertEqual(neo_agent_error_check(kind), {"ok": True, "problems": []})

    # 試験名: 一覧外の文字列は ok が false で problems に 1 件入る
    def test_unknown_string_adds_problem(self):
        result = neo_agent_error_check("crash")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 試験名: 文字列でない値は TypeError
    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_error_check(None)


if __name__ == "__main__":
    unittest.main()
