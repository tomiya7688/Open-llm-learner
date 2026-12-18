import unittest

from neo_export_name_check import neo_export_name_check


class NeoExportNameCheckTest(unittest.TestCase):
    # 正常系: 形式に合う名前は ok になることを確認する

    def test_valid_names_are_ok(self):
        self.assertEqual(neo_export_name_check("model_v2-final"), {"ok": True, "problems": []})
        self.assertEqual(neo_export_name_check("a"), {"ok": True, "problems": []})
        self.assertEqual(neo_export_name_check("a" * 64), {"ok": True, "problems": []})

    # 拒否系: 形式に合わない名前は problems に入ることを確認する

    def test_invalid_names_are_reported(self):
        for name in ["", "a" * 65, "Model", "a b", "名前", "a/b", "a\n"]:
            with self.subTest(name=name):
                result = neo_export_name_check(name)
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    def test_rejects_non_string(self):
        with self.assertRaises(TypeError):
            neo_export_name_check(None)
        with self.assertRaises(TypeError):
            neo_export_name_check(12)


if __name__ == "__main__":
    unittest.main()
