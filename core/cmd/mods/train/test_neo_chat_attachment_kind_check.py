# 判断: 純粋関数。副作用なし。
import json
import os
import unittest

from neo_chat_attachment_kind_check import neo_chat_attachment_kind_check


class NeoChatAttachmentKindCheckTest(unittest.TestCase):
    # 正常系: image・text・audio は ok
    def test_ok_kinds(self):
        for kind in ("image", "text", "audio"):
            self.assertEqual(neo_chat_attachment_kind_check(kind), {"ok": True, "problems": []})

    # 異常系: それ以外は問題を 1 件入れて ok を False にする
    def test_unknown_kind(self):
        for kind in ("video", "Image", ""):
            result = neo_chat_attachment_kind_check(kind)
            self.assertFalse(result["ok"])
            self.assertEqual(len(result["problems"]), 1)

    # 型違い: str 以外は TypeError
    def test_type_error(self):
        for value in (None, 1, False):
            with self.assertRaises(TypeError):
                neo_chat_attachment_kind_check(value)

    # 公開関数の直前の JSON 風コメントが json.loads で読めること
    def test_comment_is_json(self):
        path = os.path.join(os.path.dirname(__file__), "neo_chat_attachment_kind_check.py")
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        index = lines.index("def neo_chat_attachment_kind_check(kind: str) -> dict:")
        data = json.loads(lines[index - 1][1:].strip())
        self.assertIn("責務", data)


if __name__ == "__main__":
    unittest.main()
