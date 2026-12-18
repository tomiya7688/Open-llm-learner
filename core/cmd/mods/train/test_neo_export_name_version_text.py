import unittest

from neo_export_name_version_text import neo_export_name_version_text


class NeoExportNameVersionTextTest(unittest.TestCase):
    # 正常系: 名前と版から「名前-vN」を作る

    def test_joins_name_and_version(self):
        self.assertEqual(neo_export_name_version_text("model", 3), "model-v3")
        self.assertEqual(neo_export_name_version_text("neo", 1), "neo-v1")

    # 範囲境界: 版は 1 が下限、空の名前は ValueError

    def test_version_lower_bound_is_one(self):
        self.assertEqual(neo_export_name_version_text("a", 1), "a-v1")
        with self.assertRaises(ValueError):
            neo_export_name_version_text("a", 0)

    def test_rejects_empty_name(self):
        with self.assertRaises(ValueError):
            neo_export_name_version_text("", 1)
        with self.assertRaises(ValueError):
            neo_export_name_version_text("   ", 1)

    # 拒否系: 型違い（bool を含む）を確認する

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_export_name_version_text(None, 1)
        with self.assertRaises(TypeError):
            neo_export_name_version_text("a", True)
        with self.assertRaises(TypeError):
            neo_export_name_version_text("a", 1.0)


if __name__ == "__main__":
    unittest.main()
