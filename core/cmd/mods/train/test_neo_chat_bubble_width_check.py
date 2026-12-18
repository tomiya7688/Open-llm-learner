import json
import os
import unittest

from neo_chat_bubble_width_check import neo_chat_bubble_width_check


class TestNeoChatBubbleWidthCheck(unittest.TestCase):
    # 補足: 公開関数の直前の JSON 風コメントが json.loads で読めること
    def test_json_comment_is_parseable(self):
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "neo_chat_bubble_width_check.py")
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        comment = next(line for line in lines if line.startswith("# {"))
        data = json.loads(comment[1:].strip())
        self.assertIn("責務", data)
        self.assertIn("エラー", data)

    # 正常系: 範囲内の幅は ok
    def test_typical_is_ok(self):
        self.assertEqual(neo_chat_bubble_width_check(70), {"ok": True, "problems": []})

    # 境界: 40 と 100 を含む
    def test_lower_bound_is_ok(self):
        self.assertTrue(neo_chat_bubble_width_check(40)["ok"])

    def test_upper_bound_is_ok(self):
        self.assertTrue(neo_chat_bubble_width_check(100)["ok"])

    # 範囲外は problems に入る（例外にはしない）
    def test_below_lower_bound_reports_problem(self):
        self.assertEqual(
            neo_chat_bubble_width_check(39),
            {"ok": False, "problems": ["吹き出しの幅が範囲外"]},
        )

    def test_above_upper_bound_reports_problem(self):
        self.assertFalse(neo_chat_bubble_width_check(101)["ok"])

    # 型エラー: bool、float、str は TypeError
    def test_bool_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_bubble_width_check(True)

    def test_float_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_bubble_width_check(70.0)

    def test_str_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_bubble_width_check("70")


if __name__ == "__main__":
    unittest.main()
