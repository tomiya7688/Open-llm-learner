# 判断: 純粋関数。副作用なし。
import json
import os
import unittest

from neo_chat_image_aspect_check import neo_chat_image_aspect_check


class NeoChatImageAspectCheckTest(unittest.TestCase):
    # 正常系: 対応する縦横比は ok
    def test_supported_aspect_is_ok(self):
        for aspect in ("1:1", "4:3", "16:9", "3:4", "9:16"):
            self.assertEqual(neo_chat_image_aspect_check(aspect), {"ok": True, "problems": []})

    # 問題系: 対応外の縦横比は problems に入る
    def test_unsupported_aspect_reports_problem(self):
        result = neo_chat_image_aspect_check("2:1")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 問題系: 空文字は problems に入る
    def test_empty_string_reports_problem(self):
        self.assertFalse(neo_chat_image_aspect_check("")["ok"])

    # 型エラー: str 以外は TypeError
    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_aspect_check(None)

    # 補足: 直前の JSON 風コメントが json.loads で読める
    def test_json_comment_is_parseable(self):
        path = os.path.join(os.path.dirname(__file__), "neo_chat_image_aspect_check.py")
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        index = next(i for i, line in enumerate(lines) if line.startswith("def neo_chat_image_aspect_check"))
        comment = json.loads(lines[index - 1][2:])
        self.assertEqual(comment["戻り値"], "ok（bool）と problems（str の一覧）を持つ辞書")


if __name__ == "__main__":
    unittest.main()
