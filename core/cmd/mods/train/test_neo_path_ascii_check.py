# 判断: 純粋関数。副作用なし。
import json
import unittest
from pathlib import Path

from neo_path_ascii_check import neo_path_ascii_check


class NeoPathAsciiCheckTest(unittest.TestCase):
    # 正常系: 許可文字だけの名前は ok になる
    def test_allowed_names_ok(self):
        self.assertEqual(neo_path_ascii_check("data-set_1.v2/out"), {"ok": True, "problems": []})

    # 境界: 空は不正、260 字はちょうど ok、261 字は不正
    def test_length_boundary(self):
        self.assertFalse(neo_path_ascii_check("")["ok"])
        self.assertTrue(neo_path_ascii_check("a" * 260)["ok"])
        self.assertEqual(neo_path_ascii_check("a" * 261)["problems"], ["保存先の名前が不正"])

    # 許可外: 日本語・空白・全角英数字は不正
    def test_disallowed_chars(self):
        for name in ["保存先", "a b", "ａｂｃ", "a:b"]:
            with self.subTest(name=name):
                self.assertFalse(neo_path_ascii_check(name)["ok"])

    # 型エラー: str 以外は TypeError
    def test_type_errors(self):
        with self.assertRaises(TypeError):
            neo_path_ascii_check(None)
        with self.assertRaises(TypeError):
            neo_path_ascii_check(b"abc")

    # JSON 風コメントは # を外すと json.loads で読めること
    def test_comment_is_json(self):
        lines = Path(__file__).with_name("neo_path_ascii_check.py").read_text(encoding="utf-8").splitlines()
        comments = [line[1:] for line in lines if line.startswith("# {")]
        self.assertGreaterEqual(len(comments), 1)
        for text in comments:
            json.loads(text)


if __name__ == "__main__":
    unittest.main()
