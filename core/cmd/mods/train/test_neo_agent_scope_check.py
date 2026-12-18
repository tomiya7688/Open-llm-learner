import unittest

from neo_agent_scope_check import neo_agent_scope_check


class NeoAgentScopeCheckTest(unittest.TestCase):
    # 正常系: 対象が許可の一覧に含まれれば ok

    def test_ok_when_listed(self):
        self.assertEqual(
            neo_agent_scope_check("notes/a.txt", ["notes/a.txt", "notes/b.txt"]),
            {"ok": True, "problems": []},
        )

    def test_ok_single_entry(self):
        self.assertEqual(neo_agent_scope_check("x", ["x"]), {"ok": True, "problems": []})

    # 境界: 空の一覧、大文字小文字の違い、部分一致は範囲外

    def test_reports_empty_allowed_list(self):
        self.assertEqual(neo_agent_scope_check("x", []), {"ok": False, "problems": ["範囲外の対象"]})

    def test_reports_not_listed(self):
        self.assertEqual(neo_agent_scope_check("c", ["a", "b"]), {"ok": False, "problems": ["範囲外の対象"]})

    def test_case_sensitive_match(self):
        self.assertEqual(neo_agent_scope_check("A", ["a"]), {"ok": False, "problems": ["範囲外の対象"]})

    def test_partial_match_is_not_listed(self):
        self.assertEqual(neo_agent_scope_check("note", ["notes"]), {"ok": False, "problems": ["範囲外の対象"]})

    # 例外系: 型違いは TypeError

    def test_non_str_target_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_scope_check(1, ["1"])

    def test_tuple_allowed_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_scope_check("a", ("a",))

    def test_non_str_item_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_scope_check("a", ["a", 1])


if __name__ == "__main__":
    unittest.main()
