# 判断: 純粋関数。副作用なし。
import json
import os
import unittest

from neo_chat_image_batch_check import neo_chat_image_batch_check


class NeoChatImageBatchCheckTest(unittest.TestCase):
    # 正常系: 範囲内の件数は ok
    def test_within_range_is_ok(self):
        self.assertEqual(neo_chat_image_batch_check(2), {"ok": True, "problems": []})

    # 境界: 下限 1 と上限 4 は ok
    def test_bounds_are_ok(self):
        self.assertTrue(neo_chat_image_batch_check(1)["ok"])
        self.assertTrue(neo_chat_image_batch_check(4)["ok"])

    # 境界: 0 は範囲外として problems に入る
    def test_zero_reports_problem(self):
        self.assertFalse(neo_chat_image_batch_check(0)["ok"])

    # 境界: 5 は範囲外として problems に入る
    def test_over_max_reports_problem(self):
        result = neo_chat_image_batch_check(5)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 型エラー: str は TypeError
    def test_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_batch_check("2")

    # 型エラー: bool は int として扱わず TypeError
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_batch_check(True)

    # 補足: 直前の JSON 風コメントが json.loads で読める
    def test_json_comment_is_parseable(self):
        path = os.path.join(os.path.dirname(__file__), "neo_chat_image_batch_check.py")
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        index = next(i for i, line in enumerate(lines) if line.startswith("def neo_chat_image_batch_check"))
        comment = json.loads(lines[index - 1][2:])
        self.assertEqual(comment["引数"]["count"], "一度に作る画像の件数（int）")


if __name__ == "__main__":
    unittest.main()
