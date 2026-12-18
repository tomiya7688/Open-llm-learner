import unittest

from neo_relpath_check import relpath_check


class RelpathCheckTest(unittest.TestCase):
    # 正常系: 安全な相対パスは True になることを確認する

    def test_simple_name_is_ok(self):
        self.assertTrue(relpath_check("file.txt"))

    def test_nested_relative_path_is_ok(self):
        self.assertTrue(relpath_check("a/b/c.txt"))

    def test_current_dir_prefix_is_ok(self):
        self.assertTrue(relpath_check("./a/b"))

    def test_dot_in_name_is_ok(self):
        self.assertTrue(relpath_check("a.b/c.d"))

    def test_single_dot_name_is_ok(self):
        self.assertTrue(relpath_check("."))

    def test_empty_string_is_ok(self):
        self.assertTrue(relpath_check(""))

    def test_underscore_and_dash_are_ok(self):
        self.assertTrue(relpath_check("my_dir-1/file_2"))

    def test_backslash_is_not_slash_prefix(self):
        self.assertTrue(relpath_check("\\x"))

    # 異常系: 絶対パスや .. を含むものは False、型違いは TypeError を確認する

    def test_leading_slash_is_not_ok(self):
        self.assertFalse(relpath_check("/etc/passwd"))

    def test_root_slash_is_not_ok(self):
        self.assertFalse(relpath_check("/"))

    def test_parent_dir_at_start_is_not_ok(self):
        self.assertFalse(relpath_check("../x"))

    def test_parent_dir_in_middle_is_not_ok(self):
        self.assertFalse(relpath_check("a/../b"))

    def test_parent_dir_at_end_is_not_ok(self):
        self.assertFalse(relpath_check("a/.."))

    def test_double_dot_inside_name_is_not_ok(self):
        self.assertFalse(relpath_check("a..b"))

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            relpath_check(None)

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            relpath_check(b"a/b")

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            relpath_check(1)


if __name__ == "__main__":
    unittest.main()
