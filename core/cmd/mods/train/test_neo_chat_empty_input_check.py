import json
import os
import unittest

from neo_chat_empty_input_check import neo_chat_empty_input_check


class TestNeoChatEmptyInputCheck(unittest.TestCase):
    # 補足: 公開関数の直前の JSON 風コメントが json.loads で読めること
    def test_json_comment_is_parseable(self):
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "neo_chat_empty_input_check.py")
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        comment = next(line for line in lines if line.startswith("# {"))
        data = json.loads(comment[1:].strip())
        self.assertIn("責務", data)
        self.assertIn("エラー", data)

    # 正常系: 文字がある入力は ok
    def test_text_is_ok(self):
        self.assertEqual(neo_chat_empty_input_check("質問です"), {"ok": True, "problems": []})

    def test_text_with_surrounding_spaces_is_ok(self):
        self.assertTrue(neo_chat_empty_input_check("  質問  ")["ok"])

    # 空の入力: 空文字と空白だけ（空白・タブ・改行）は problems に「空の入力」
    def test_empty_string_reports_problem(self):
        self.assertEqual(
            neo_chat_empty_input_check(""),
            {"ok": False, "problems": ["空の入力"]},
        )

    def test_spaces_only_reports_problem(self):
        self.assertEqual(
            neo_chat_empty_input_check("   "),
            {"ok": False, "problems": ["空の入力"]},
        )

    def test_tabs_and_newlines_only_reports_problem(self):
        self.assertFalse(neo_chat_empty_input_check("\t\n \r\n")["ok"])

    # 型エラー: None、bytes、int は TypeError
    def test_none_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_empty_input_check(None)

    def test_bytes_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_empty_input_check(b"")

    def test_int_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_empty_input_check(0)


if __name__ == "__main__":
    unittest.main()
