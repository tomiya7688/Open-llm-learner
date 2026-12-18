# 判断: 純粋関数。副作用なし。
import json
import os
import unittest

from neo_chat_image_batch_text import neo_chat_image_batch_text


class NeoChatImageBatchTextTest(unittest.TestCase):
    # 正常系: 件数を「N 枚同時」にする
    def test_formats_count(self):
        self.assertEqual(neo_chat_image_batch_text(3), "3 枚同時")

    # 境界: 下限 1 と上限 4 は表示できる
    def test_bounds_are_formatted(self):
        self.assertEqual(neo_chat_image_batch_text(1), "1 枚同時")
        self.assertEqual(neo_chat_image_batch_text(4), "4 枚同時")

    # 境界: 0 は ValueError
    def test_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_image_batch_text(0)

    # 境界: 5 は ValueError
    def test_over_max_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_image_batch_text(5)

    # 型エラー: str は TypeError
    def test_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_batch_text("3")

    # 型エラー: bool は int として扱わず TypeError
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_batch_text(False)

    # 補足: 直前の JSON 風コメントが json.loads で読める
    def test_json_comment_is_parseable(self):
        path = os.path.join(os.path.dirname(__file__), "neo_chat_image_batch_text.py")
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        index = next(i for i, line in enumerate(lines) if line.startswith("def neo_chat_image_batch_text"))
        comment = json.loads(lines[index - 1][2:])
        self.assertEqual(comment["戻り値"], "表示文（str）")


if __name__ == "__main__":
    unittest.main()
