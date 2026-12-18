# 判断: 純粋関数。副作用なし。
import json
import os
import unittest

from neo_chat_attachment_name_check import neo_chat_attachment_name_check


class NeoChatAttachmentNameCheckTest(unittest.TestCase):
    # 正常系: 空でなく 255 文字以下なら ok になる
    def test_ok_name(self):
        self.assertEqual(neo_chat_attachment_name_check("report.txt"), {"ok": True, "problems": []})

    # 境界: 255 文字ちょうどは ok、256 文字は問題になる
    def test_length_boundary(self):
        self.assertTrue(neo_chat_attachment_name_check("a" * 255)["ok"])
        result = neo_chat_attachment_name_check("a" * 256)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 異常系: 空の名前は問題になる
    def test_empty_name(self):
        result = neo_chat_attachment_name_check("")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 型違い: str 以外は TypeError、bool も拒否する
    def test_type_error(self):
        for value in (None, 1, b"name", True):
            with self.assertRaises(TypeError):
                neo_chat_attachment_name_check(value)

    # 公開関数の直前の JSON 風コメントが json.loads で読めること
    def test_comment_is_json(self):
        path = os.path.join(os.path.dirname(__file__), "neo_chat_attachment_name_check.py")
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        index = lines.index("def neo_chat_attachment_name_check(name: str) -> dict:")
        data = json.loads(lines[index - 1][1:].strip())
        self.assertIn("責務", data)


if __name__ == "__main__":
    unittest.main()
