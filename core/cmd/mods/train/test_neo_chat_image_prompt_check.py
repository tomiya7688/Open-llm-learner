# 判断: 純粋関数。副作用なし。
import json
import os
import unittest

from neo_chat_image_prompt_check import neo_chat_image_prompt_check


class NeoChatImagePromptCheckTest(unittest.TestCase):
    # 正常系: 文字のある指示文は ok
    def test_text_is_ok(self):
        self.assertEqual(neo_chat_image_prompt_check("猫の絵"), {"ok": True, "problems": []})

    # 境界: 2000 文字ちょうどは ok
    def test_exact_max_length_is_ok(self):
        self.assertTrue(neo_chat_image_prompt_check("a" * 2000)["ok"])

    # 境界: 2001 文字は problems に入る
    def test_over_max_length_reports_problem(self):
        result = neo_chat_image_prompt_check("a" * 2001)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 問題系: 空文字は problems に入る
    def test_empty_reports_problem(self):
        self.assertFalse(neo_chat_image_prompt_check("")["ok"])

    # 問題系: 空白だけの指示文は problems に入る
    def test_whitespace_only_reports_problem(self):
        self.assertFalse(neo_chat_image_prompt_check(" \n\t ")["ok"])

    # 型エラー: str 以外は TypeError
    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_prompt_check(["猫"])

    # 補足: 直前の JSON 風コメントが json.loads で読める
    def test_json_comment_is_parseable(self):
        path = os.path.join(os.path.dirname(__file__), "neo_chat_image_prompt_check.py")
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        index = next(i for i, line in enumerate(lines) if line.startswith("def neo_chat_image_prompt_check"))
        comment = json.loads(lines[index - 1][2:])
        self.assertEqual(comment["引数"]["prompt"], "画像の指示文（str）")


if __name__ == "__main__":
    unittest.main()
