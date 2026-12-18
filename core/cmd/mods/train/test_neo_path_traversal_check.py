# 判断: 純粋関数。副作用なし。
import json
import unittest
from pathlib import Path

from neo_path_traversal_check import neo_path_traversal_check


class NeoPathTraversalCheckTest(unittest.TestCase):
    # 正常系: 普通の相対パスと「..」を含む名前（要素ではない）は ok
    def test_relative_paths_ok(self):
        self.assertEqual(neo_path_traversal_check("models/run1"), {"ok": True, "problems": []})
        self.assertTrue(neo_path_traversal_check("a/..b/c")["ok"])

    # 境界: 空文字は要素が無いので ok、「..」だけは不正
    def test_boundaries(self):
        self.assertTrue(neo_path_traversal_check("")["ok"])
        self.assertFalse(neo_path_traversal_check("..")["ok"])

    # 外へ出る: 「..」の要素、先頭の /、バックスラッシュ区切りの「..」は不正
    def test_traversal_detected(self):
        for path in ["../x", "a/../b", "a\\..\\b", "/etc/passwd", "\\abs"]:
            with self.subTest(path=path):
                self.assertEqual(neo_path_traversal_check(path)["problems"], ["パスが外へ出る"])

    # 型エラー: str 以外は TypeError
    def test_type_errors(self):
        with self.assertRaises(TypeError):
            neo_path_traversal_check(None)
        with self.assertRaises(TypeError):
            neo_path_traversal_check(["a"])

    # JSON 風コメントは # を外すと json.loads で読めること
    def test_comment_is_json(self):
        lines = Path(__file__).with_name("neo_path_traversal_check.py").read_text(encoding="utf-8").splitlines()
        comments = [line[1:] for line in lines if line.startswith("# {")]
        self.assertGreaterEqual(len(comments), 1)
        for text in comments:
            json.loads(text)


if __name__ == "__main__":
    unittest.main()
