import unittest

from neo_url_path_check import check_url_path


class CheckUrlPathTest(unittest.TestCase):
    # 正常系: 仕様どおりのパスが ok になることを確認する

    def test_accepts_absolute_path(self):
        self.assertEqual(check_url_path("/a/b.txt"), {"ok": True, "problems": []})

    def test_accepts_root(self):
        # 境界値: ルートだけのパスは先頭が / なので有効
        self.assertEqual(check_url_path("/"), {"ok": True, "problems": []})

    # 値エラー（problems）: 各規則の違反を確認する

    def test_accepts_single_dots_in_names(self):
        # 境界値: 「..」を含まない 1 つずつの . は有効（拡張子の . など）
        self.assertTrue(check_url_path("/a/b.c.txt")["ok"])

    def test_rejects_missing_leading_slash(self):
        # 空文字も先頭が / でないため問題になる（空を有効にしない）
        self.assertFalse(check_url_path("a/b")["ok"])
        self.assertFalse(check_url_path("")["ok"])

    def test_rejects_parent_reference(self):
        result = check_url_path("/a/../b")
        self.assertFalse(result["ok"])
        self.assertIn(".. を含めることはできません", result["problems"])

    def test_rejects_space_and_control_characters(self):
        # 空白・タブ・改行・DEL・全角空白を、どれも問題として扱う
        for bad in ["/a b", "/a\tb", "/a\nb", "/a\x7fb", "/a\u3000b"]:
            with self.subTest(bad=bad):
                self.assertFalse(check_url_path(bad)["ok"])

    def test_collects_all_problems(self):
        # 問題は途中で止めず、3 つの違反をすべて返す
        result = check_url_path("a..b c")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 3)

    # 型エラー: str 以外は TypeError にする

    def test_rejects_non_string(self):
        for bad in [None, 0, b"/a", ["/a"]]:
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    check_url_path(bad)


if __name__ == "__main__":
    unittest.main()
