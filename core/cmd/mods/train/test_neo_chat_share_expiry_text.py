#!/usr/bin/env python3
# 判断: 純粋関数。副作用なし。
# neo_chat_share_expiry_text の試験。外部接続・ファイル入出力は行わない。
import json
import pathlib
import unittest

from neo_chat_share_expiry_text import neo_chat_share_expiry_text


class NeoChatShareExpiryTextTest(unittest.TestCase):
    # 責務: 期限の文言化、範囲境界、型検査を確かめる
    def test_文言になる(self):
        self.assertEqual(neo_chat_share_expiry_text(1), "1 日後まで")
        self.assertEqual(neo_chat_share_expiry_text(30), "30 日後まで")

    def test_範囲外はValueError(self):
        for 値 in (0, 31, -1):
            with self.subTest(値=値):
                with self.assertRaises(ValueError):
                    neo_chat_share_expiry_text(値)

    def test_型違いはTypeError(self):
        for 値 in (True, 1.0, "7", None):
            with self.subTest(値=値):
                with self.assertRaises(TypeError):
                    neo_chat_share_expiry_text(値)

    def test_JSON風コメントが読める(self):
        ソース = pathlib.Path(__file__).with_name("neo_chat_share_expiry_text.py").read_text(encoding="utf-8").splitlines()
        行 = ソース[ソース.index("def neo_chat_share_expiry_text(days):") - 1]
        self.assertIsInstance(json.loads(行[1:]), dict)


if __name__ == "__main__":
    unittest.main()
