import unittest

from neo_path_safe_check import check_relative_path


class CheckRelativePathTest(unittest.TestCase):
    # 正常系: 安全な相対パスは ok になることを確認する

    def test_accepts_safe_relative_paths(self):
        for path in ("data/train.txt", "a\\b\\c.json", "model.bin"):
            result = check_relative_path(path)
            self.assertTrue(result["ok"], path)
            self.assertEqual(result["problems"], [])

    # 拒否系: 絶対パスを / と \ とドライブ指定の両方で問題にする

    def test_rejects_absolute_paths(self):
        for path in ("/etc/passwd", "\\temp\\x", "C:\\data"):
            result = check_relative_path(path)
            self.assertFalse(result["ok"], path)
            self.assertEqual(len(result["problems"]), 1)

    def test_rejects_parent_reference_in_either_separator(self):
        for path in ("../x", "a/../b", "a\\..\\b"):
            self.assertFalse(check_relative_path(path)["ok"], path)

    def test_rejects_empty_and_nul(self):
        self.assertFalse(check_relative_path("")["ok"])
        result = check_relative_path("a\x00b")
        self.assertFalse(result["ok"])
        self.assertIn("NUL", result["problems"][0])

    def test_collects_all_problems_at_once(self):
        result = check_relative_path("/a/../b\x00")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 3)

    # 型エラー: str 以外を拒否する

    def test_rejects_non_string(self):
        for path in (None, 1, b"a/b"):
            with self.assertRaises(TypeError):
                check_relative_path(path)


if __name__ == "__main__":
    unittest.main()
