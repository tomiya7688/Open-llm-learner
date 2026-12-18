import json
import os
import unittest

from neo_chat_newline_check import neo_chat_newline_check


class TestNeoChatNewlineCheck(unittest.TestCase):
    # 補足: 公開関数の直前の JSON 風コメントが json.loads で読めること
    def test_json_comment_is_parseable(self):
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "neo_chat_newline_check.py")
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        comment = next(line for line in lines if line.startswith("# {"))
        data = json.loads(comment[1:].strip())
        self.assertIn("責務", data)
        self.assertIn("エラー", data)

    # 正常系: 1000 文字以下は ok
    def test_short_is_ok(self):
        self.assertEqual(neo_chat_newline_check("こんにちは\n元気？"), {"ok": True, "problems": []})

    def test_empty_is_ok(self):
        self.assertTrue(neo_chat_newline_check("")["ok"])

    # 境界: ちょうど 1000 文字は ok、1001 文字は problems
    def test_exactly_1000_is_ok(self):
        self.assertTrue(neo_chat_newline_check("a" * 1000)["ok"])

    def test_1001_reports_problem(self):
        self.assertEqual(
            neo_chat_newline_check("a" * 1001),
            {"ok": False, "problems": ["入力が 1000 文字を超えている"]},
        )

    # 改行も 1 文字として数える
    def test_newlines_count_as_characters(self):
        self.assertFalse(neo_chat_newline_check("\n" * 1001)["ok"])

    # 型エラー: None、bytes、int は TypeError
    def test_none_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_newline_check(None)

    def test_bytes_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_newline_check(b"abc")

    def test_int_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_newline_check(1000)


if __name__ == "__main__":
    unittest.main()
