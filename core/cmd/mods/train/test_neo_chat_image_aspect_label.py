# 判断: 純粋関数。副作用なし。
import json
import os
import unittest

from neo_chat_image_aspect_label import neo_chat_image_aspect_label


class NeoChatImageAspectLabelTest(unittest.TestCase):
    # 正常系: 1:1 は正方形の表示名になる
    def test_square_label(self):
        self.assertEqual(neo_chat_image_aspect_label("1:1"), "正方形")

    # 正常系: 対応する縦横比はすべて表示名に変わる
    def test_all_supported_aspects_have_labels(self):
        for aspect in ("1:1", "4:3", "16:9", "3:4", "9:16"):
            self.assertIsInstance(neo_chat_image_aspect_label(aspect), str)

    # 正常系: 16:9 はワイドの表示名になる
    def test_wide_label(self):
        self.assertEqual(neo_chat_image_aspect_label("16:9"), "ワイド 16:9")

    # 値エラー: 対応外の縦横比は ValueError
    def test_unsupported_aspect_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_image_aspect_label("2:1")

    # 値エラー: 空文字は ValueError
    def test_empty_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_image_aspect_label("")

    # 型エラー: str 以外は TypeError
    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_aspect_label(1)

    # 補足: 直前の JSON 風コメントが json.loads で読める
    def test_json_comment_is_parseable(self):
        path = os.path.join(os.path.dirname(__file__), "neo_chat_image_aspect_label.py")
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        index = next(i for i, line in enumerate(lines) if line.startswith("def neo_chat_image_aspect_label"))
        comment = json.loads(lines[index - 1][2:])
        self.assertEqual(comment["責務"], "画像の縦横比を表示名に変える")


if __name__ == "__main__":
    unittest.main()
