import unittest

from neo_zip_entry_check import neo_zip_entry_check


class NeoZipEntryCheckTest(unittest.TestCase):
    # 正常系: 安全な名前は ok になることを確認する

    def test_safe_names_are_ok(self):
        self.assertEqual(neo_zip_entry_check("data/file.txt"), {"ok": True, "problems": []})
        self.assertEqual(neo_zip_entry_check("a.b/c"), {"ok": True, "problems": []})

    # 拒否系: 「..」や先頭の「/」を問題として返すことを確認する

    def test_parent_reference_is_problem(self):
        result = neo_zip_entry_check("../secret.txt")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_absolute_path_is_problem(self):
        result = neo_zip_entry_check("/etc/passwd")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_zip_entry_check(b"a.txt")


if __name__ == "__main__":
    unittest.main()
