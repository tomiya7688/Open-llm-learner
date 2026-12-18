import json
import os
import unittest

from neo_chat_theme_check import neo_chat_theme_check


class TestNeoChatThemeCheck(unittest.TestCase):
    # 正常系: light・dark・system は ok
    def test_light_is_ok(self):
        self.assertEqual(neo_chat_theme_check("light"), {"ok": True, "problems": []})

    def test_dark_is_ok(self):
        self.assertTrue(neo_chat_theme_check("dark")["ok"])

    def test_system_is_ok(self):
        self.assertTrue(neo_chat_theme_check("system")["ok"])

    # 異常系: 3つ以外の文字列は problems に入る（大文字小文字も区別）
    def test_other_value_reports_problem(self):
        self.assertEqual(
            neo_chat_theme_check("blue"),
            {"ok": False, "problems": ["配色が light・dark・system 以外"]},
        )

    def test_uppercase_reports_problem(self):
        self.assertFalse(neo_chat_theme_check("Dark")["ok"])

    def test_empty_string_reports_problem(self):
        self.assertFalse(neo_chat_theme_check("")["ok"])

    # 型エラー: None、int、bytes は TypeError
    def test_none_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_theme_check(None)

    def test_int_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_theme_check(1)

    def test_bytes_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_theme_check(b"dark")

    # 補足: 公開関数の直前の JSON 風コメントが json.loads で読めること
    def test_json_comment_is_parseable(self):
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "neo_chat_theme_check.py")
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        comment = next(line for line in lines if line.startswith("# {"))
        data = json.loads(comment[1:].strip())
        self.assertIn("責務", data)
        self.assertIn("エラー", data)


if __name__ == "__main__":
    unittest.main()
