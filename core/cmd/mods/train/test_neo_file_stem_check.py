import unittest

from neo_file_stem_check import file_stem_check


class FileStemCheckTest(unittest.TestCase):
    # 正常系: 拡張子の除去と例外的な名前の扱いを確認する

    def test_removes_simple_extension(self):
        self.assertEqual(file_stem_check("report.txt"), "report")

    def test_removes_only_last_extension(self):
        self.assertEqual(file_stem_check("a.tar.gz"), "a.tar")

    def test_name_without_extension_is_kept(self):
        self.assertEqual(file_stem_check("data"), "data")

    def test_leading_dot_name_is_kept(self):
        self.assertEqual(file_stem_check(".bashrc"), ".bashrc")

    def test_trailing_dot_is_removed(self):
        self.assertEqual(file_stem_check("abc."), "abc")

    def test_japanese_name(self):
        self.assertEqual(file_stem_check("日本語.md"), "日本語")

    def test_name_with_spaces(self):
        self.assertEqual(file_stem_check("name with space.py"), "name with space")

    def test_multiple_dots_keep_inner_dots(self):
        self.assertEqual(file_stem_check("x.y.z.w"), "x.y.z")

    # 異常系: 空の名前・区切り文字・型違いを確認する

    def test_empty_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            file_stem_check("")

    def test_slash_raises_value_error(self):
        with self.assertRaises(ValueError):
            file_stem_check("a/b.txt")

    def test_backslash_raises_value_error(self):
        with self.assertRaises(ValueError):
            file_stem_check("a\\b.txt")

    def test_absolute_path_raises_value_error(self):
        with self.assertRaises(ValueError):
            file_stem_check("/etc/passwd")

    def test_trailing_slash_raises_value_error(self):
        with self.assertRaises(ValueError):
            file_stem_check("dir/")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            file_stem_check(None)

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            file_stem_check(10)

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            file_stem_check(b"a.txt")


if __name__ == "__main__":
    unittest.main()
