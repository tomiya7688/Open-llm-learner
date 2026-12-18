#!/usr/bin/env python3
# 判断: 純粋関数。副作用なし。
# neo_chat_reaction_check の試験。外部接続・ファイル入出力は行わない。
import json
import pathlib
import unittest

from neo_chat_reaction_check import neo_chat_reaction_check


class NeoChatReactionCheckTest(unittest.TestCase):
    # 責務: 反応コードの許容判定と型検査を確かめる
    def test_許可値はok(self):
        for 値 in ("good", "bad", "none"):
            with self.subTest(値=値):
                self.assertEqual(neo_chat_reaction_check(値), {"ok": True, "problems": []})

    def test_範囲外はproblemsに入る(self):
        結果 = neo_chat_reaction_check("like")
        self.assertFalse(結果["ok"])
        self.assertEqual(len(結果["problems"]), 1)

    def test_型違いはTypeError(self):
        for 値 in (None, 1, b"good"):
            with self.subTest(値=値):
                with self.assertRaises(TypeError):
                    neo_chat_reaction_check(値)

    def test_JSON風コメントが読める(self):
        ソース = pathlib.Path(__file__).with_name("neo_chat_reaction_check.py").read_text(encoding="utf-8").splitlines()
        行 = ソース[ソース.index("def neo_chat_reaction_check(reaction):") - 1]
        self.assertIsInstance(json.loads(行[1:]), dict)


if __name__ == "__main__":
    unittest.main()
