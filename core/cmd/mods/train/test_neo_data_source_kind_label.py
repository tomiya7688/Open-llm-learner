import json
import os
import unittest

from neo_data_source_kind_label import neo_data_source_kind_label

_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "neo_data_source_kind_label.py")


class NeoDataSourceKindLabelTest(unittest.TestCase):
    def test_label_for_each_kind(self):
        self.assertEqual(neo_data_source_kind_label("manual"), "手入力")
        self.assertEqual(neo_data_source_kind_label("import"), "取り込み")
        self.assertEqual(neo_data_source_kind_label("generated"), "生成")
        self.assertEqual(neo_data_source_kind_label("shared"), "共有")

    def test_unknown_kind_is_value_error(self):
        for kind in ("", "other", "Manual"):
            with self.assertRaises(ValueError):
                neo_data_source_kind_label(kind)

    def test_non_str_is_type_error(self):
        for kind in (None, 1, b"manual"):
            with self.assertRaises(TypeError):
                neo_data_source_kind_label(kind)

    def test_comment_rules(self):
        with open(_PATH, encoding="utf-8") as f:
            lines = f.read().splitlines()
        self.assertEqual(lines[0], "# 判断: 純粋関数。副作用なし。")
        idx = lines.index("def neo_data_source_kind_label(kind):")
        self.assertTrue(lines[idx - 1].startswith("# {"))
        data = json.loads(lines[idx - 1][1:])
        self.assertEqual(set(data), {"責務", "処理", "引数", "戻り値", "エラー"})


if __name__ == "__main__":
    unittest.main()
