import unittest

from neo_filename_stem_text import filename_stem


class FilenameStemTest(unittest.TestCase):
    # 正常系: 普通の拡張子が 1 つ外れることを確認する

    def test_removes_single_extension(self):
        self.assertEqual(filename_stem("report.txt"), "report")
        self.assertEqual(filename_stem("file.JSON"), "file")

    def test_removes_only_last_extension(self):
        # 複数の . がある時は、最後の 1 つだけを外す
        self.assertEqual(filename_stem("archive.tar.gz"), "archive.tar")

    def test_keeps_non_ascii_stem(self):
        self.assertEqual(filename_stem("日本語.テキスト"), "日本語")

    # 境界値: 拡張子が無い・隠しファイル・末尾の . の扱いを確認する

    def test_name_without_extension_is_kept(self):
        self.assertEqual(filename_stem("README"), "README")

    def test_leading_dot_only_is_not_an_extension(self):
        # 先頭の . だけの名前は全体を返す（.bashrc の仕様）
        self.assertEqual(filename_stem(".bashrc"), ".bashrc")
        self.assertEqual(filename_stem(".hidden.txt"), ".hidden")

    def test_dots_only_prefix_keeps_whole_name(self):
        self.assertEqual(filename_stem("..x"), "..x")
        self.assertEqual(filename_stem("..."), "...")

    def test_trailing_dot_is_removed_as_separator(self):
        self.assertEqual(filename_stem("name."), "name")

    # 値エラー・型エラー: 空文字は ValueError、型違いは TypeError にする

    def test_rejects_empty_name(self):
        with self.assertRaises(ValueError):
            filename_stem("")

    def test_rejects_non_string(self):
        for bad in [None, 3, b"x.txt"]:
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    filename_stem(bad)


if __name__ == "__main__":
    unittest.main()
