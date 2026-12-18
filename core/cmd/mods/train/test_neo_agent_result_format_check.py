import unittest

from neo_agent_result_format_check import neo_agent_result_format_check


class NeoAgentResultFormatCheckTest(unittest.TestCase):
    # text・json・list は ok、それ以外は problems に入ることを確かめる
    def test_allowed_formats_are_ok(self):
        for fmt in ("text", "json", "list"):
            with self.subTest(fmt=fmt):
                self.assertEqual(neo_agent_result_format_check(fmt), {"ok": True, "problems": []})

    def test_other_format_is_problem(self):
        result = neo_agent_result_format_check("xml")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_non_str_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_result_format_check(None)


if __name__ == "__main__":
    unittest.main()
