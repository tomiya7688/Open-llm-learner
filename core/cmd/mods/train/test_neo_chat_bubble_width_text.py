import json
import os
import unittest

from neo_chat_bubble_width_text import neo_chat_bubble_width_text


class TestNeoChatBubbleWidthText(unittest.TestCase):
    # 補足: 公開関数の直前の JSON 風コメントが json.loads で読めること
    def test_json_comment_is_parseable(self):
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "neo_chat_bubble_width_text.py")
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        comment = next(line for line in lines if line.startswith("# {"))
        data = json.loads(comment[1:].strip())
        self.assertIn("責務", data)
        self.assertIn("エラー", data)

    # 正常系: 範囲内の幅は「幅 N%」の文字列になる
    def test_typical_text(self):
        self.assertEqual(neo_chat_bubble_width_text(70), "幅 70%")

    # 境界: 40 と 100 を含む
    def test_lower_bound_text(self):
        self.assertEqual(neo_chat_bubble_width_text(40), "幅 40%")

    def test_upper_bound_text(self):
        self.assertEqual(neo_chat_bubble_width_text(100), "幅 100%")

    # 範囲外は ValueError
    def test_below_lower_bound_rejected(self):
        with self.assertRaises(ValueError):
            neo_chat_bubble_width_text(39)

    def test_above_upper_bound_rejected(self):
        with self.assertRaises(ValueError):
            neo_chat_bubble_width_text(101)

    # 型エラー: bool、float、str は TypeError
    def test_bool_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_bubble_width_text(True)

    def test_float_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_bubble_width_text(70.0)

    def test_str_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_bubble_width_text("70")


if __name__ == "__main__":
    unittest.main()
