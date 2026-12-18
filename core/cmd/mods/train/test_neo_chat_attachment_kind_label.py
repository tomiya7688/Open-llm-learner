# 判断: 純粋関数。副作用なし。
import json
import os
import unittest

from neo_chat_attachment_kind_label import neo_chat_attachment_kind_label


class NeoChatAttachmentKindLabelTest(unittest.TestCase):
    # 正常系: 3 種類をそれぞれ表示名にする
    def test_labels(self):
        self.assertEqual(neo_chat_attachment_kind_label("image"), "画像")
        self.assertEqual(neo_chat_attachment_kind_label("text"), "テキスト")
        self.assertEqual(neo_chat_attachment_kind_label("audio"), "音声")

    # 異常系: 対応しない種類は ValueError
    def test_unknown_kind_value_error(self):
        for value in ("video", "IMAGE", ""):
            with self.assertRaises(ValueError):
                neo_chat_attachment_kind_label(value)

    # 型違い: str 以外は TypeError
    def test_type_error(self):
        for value in (None, 1, True):
            with self.assertRaises(TypeError):
                neo_chat_attachment_kind_label(value)

    # 公開関数の直前の JSON 風コメントが json.loads で読めること
    def test_comment_is_json(self):
        path = os.path.join(os.path.dirname(__file__), "neo_chat_attachment_kind_label.py")
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        index = lines.index("def neo_chat_attachment_kind_label(kind: str) -> str:")
        data = json.loads(lines[index - 1][1:].strip())
        self.assertIn("責務", data)


if __name__ == "__main__":
    unittest.main()
