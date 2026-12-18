import json
import os
import unittest

from neo_data_version_text import neo_data_version_text

_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "neo_data_version_text.py")


class NeoDataVersionTextTest(unittest.TestCase):
    def test_version_text(self):
        self.assertEqual(neo_data_version_text(1), "v 1")
        self.assertEqual(neo_data_version_text(12), "v 12")

    def test_zero_or_negative_is_value_error(self):
        for v in (0, -3):
            with self.assertRaises(ValueError):
                neo_data_version_text(v)

    def test_non_int_is_type_error(self):
        for v in ("1", 1.0, None):
            with self.assertRaises(TypeError):
                neo_data_version_text(v)

    def test_bool_is_type_error(self):
        for v in (True, False):
            with self.assertRaises(TypeError):
                neo_data_version_text(v)

    def test_comment_rules(self):
        with open(_PATH, encoding="utf-8") as f:
            lines = f.read().splitlines()
        self.assertEqual(lines[0], "# 判断: 純粋関数。副作用なし。")
        idx = lines.index("def neo_data_version_text(version):")
        self.assertTrue(lines[idx - 1].startswith("# {"))
        data = json.loads(lines[idx - 1][1:])
        self.assertEqual(set(data), {"責務", "処理", "引数", "戻り値", "エラー"})


if __name__ == "__main__":
    unittest.main()
