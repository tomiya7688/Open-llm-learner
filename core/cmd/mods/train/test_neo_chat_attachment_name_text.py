# 判断: 純粋関数。副作用なし。
import json
import os
import unittest

from neo_chat_attachment_name_text import neo_chat_attachment_name_text


class NeoChatAttachmentNameTextTest(unittest.TestCase):
    # 正常系: 前後の空白を取り除く
    def test_trims_spaces(self):
        self.assertEqual(neo_chat_attachment_name_text("  a.txt \n"), "a.txt")

    # 境界: 40 文字ちょうどはそのまま、41 文字は 39 文字＋「…」の 40 文字になる
    def test_length_boundary(self):
        self.assertEqual(neo_chat_attachment_name_text("a" * 40), "a" * 40)
        result = neo_chat_attachment_name_text("b" * 41)
        self.assertEqual(result, "b" * 39 + "…")
        self.assertEqual(len(result), 40)

    # 境界: 空白を取った後の長さで判定する
    def test_length_after_trim(self):
        self.assertEqual(neo_chat_attachment_name_text("   " + "c" * 40 + "   "), "c" * 40)

    # 型違い: str 以外は TypeError
    def test_type_error(self):
        for value in (None, 1, ["x"]):
            with self.assertRaises(TypeError):
                neo_chat_attachment_name_text(value)

    # 公開関数の直前の JSON 風コメントが json.loads で読めること
    def test_comment_is_json(self):
        path = os.path.join(os.path.dirname(__file__), "neo_chat_attachment_name_text.py")
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        index = lines.index("def neo_chat_attachment_name_text(name: str) -> str:")
        data = json.loads(lines[index - 1][1:].strip())
        self.assertIn("責務", data)


if __name__ == "__main__":
    unittest.main()
