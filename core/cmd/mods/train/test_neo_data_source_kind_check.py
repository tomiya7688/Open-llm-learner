import json
import os
import unittest

from neo_data_source_kind_check import neo_data_source_kind_check

_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "neo_data_source_kind_check.py")


class NeoDataSourceKindCheckTest(unittest.TestCase):
    def test_allowed_kinds_are_ok(self):
        for kind in ("manual", "import", "generated", "shared"):
            self.assertEqual(neo_data_source_kind_check(kind), {"ok": True, "problems": []})

    def test_other_kind_goes_to_problems(self):
        result = neo_data_source_kind_check("other")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_non_str_is_type_error(self):
        for kind in (None, 1, b"manual"):
            with self.assertRaises(TypeError):
                neo_data_source_kind_check(kind)

    def test_comment_rules(self):
        with open(_PATH, encoding="utf-8") as f:
            lines = f.read().splitlines()
        self.assertEqual(lines[0], "# 判断: 純粋関数。副作用なし。")
        idx = lines.index("def neo_data_source_kind_check(kind):")
        self.assertTrue(lines[idx - 1].startswith("# {"))
        data = json.loads(lines[idx - 1][1:])
        self.assertEqual(set(data), {"責務", "処理", "引数", "戻り値", "エラー"})


if __name__ == "__main__":
    unittest.main()
