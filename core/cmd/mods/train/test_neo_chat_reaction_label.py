#!/usr/bin/env python3
# 判断: 純粋関数。副作用なし。
# neo_chat_reaction_label の試験。外部接続・ファイル入出力は行わない。
import json
import pathlib
import unittest

from neo_chat_reaction_label import neo_chat_reaction_label


class NeoChatReactionLabelTest(unittest.TestCase):
    # 責務: 反応コードの表示名変換と異常系を確かめる
    def test_表示名に変わる(self):
        self.assertEqual(neo_chat_reaction_label("good"), "良い")
        self.assertEqual(neo_chat_reaction_label("bad"), "悪い")
        self.assertEqual(neo_chat_reaction_label("none"), "なし")

    def test_範囲外はValueError(self):
        with self.assertRaises(ValueError):
            neo_chat_reaction_label("like")
        with self.assertRaises(ValueError):
            neo_chat_reaction_label("")

    def test_型違いはTypeError(self):
        for 値 in (None, 1, b"good", ["good"]):
            with self.subTest(値=値):
                with self.assertRaises(TypeError):
                    neo_chat_reaction_label(値)

    def test_JSON風コメントが読める(self):
        ソース = pathlib.Path(__file__).with_name("neo_chat_reaction_label.py").read_text(encoding="utf-8").splitlines()
        行 = ソース[ソース.index("def neo_chat_reaction_label(reaction):") - 1]
        self.assertIsInstance(json.loads(行[1:]), dict)


if __name__ == "__main__":
    unittest.main()
