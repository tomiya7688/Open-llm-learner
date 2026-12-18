import unittest

from neo_tool_call_pick_check import neo_tool_call_pick_check


class NeoToolCallPickCheckTest(unittest.TestCase):
    # 正常系: 許可の一覧に含まれる道具は ok になる

    def test_allowed_tool_is_ok(self):
        self.assertEqual(
            neo_tool_call_pick_check("search", ["search", "read"]),
            {"ok": True, "problems": []},
        )

    # 拒否系: 一覧に無い道具は問題になる

    def test_unlisted_tool_reports_problem(self):
        self.assertEqual(
            neo_tool_call_pick_check("delete", ["search", "read"]),
            {"ok": False, "problems": ["許可されていない道具"]},
        )

    def test_empty_allowed_list_reports_problem(self):
        self.assertFalse(neo_tool_call_pick_check("search", [])["ok"])

    # 型違い: 型が違えば TypeError になる

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_tool_call_pick_check(1, ["search"])
        with self.assertRaises(TypeError):
            neo_tool_call_pick_check("search", "search")
        with self.assertRaises(TypeError):
            neo_tool_call_pick_check("search", ["search", 1])


if __name__ == "__main__":
    unittest.main()
