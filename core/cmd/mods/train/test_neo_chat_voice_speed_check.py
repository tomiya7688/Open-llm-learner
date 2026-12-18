#!/usr/bin/env python3
# 判断: 純粋関数。副作用なし。
# neo_chat_voice_speed_check の試験。外部接続・ファイル入出力は行わない。
import json
import pathlib
import unittest

from neo_chat_voice_speed_check import neo_chat_voice_speed_check


class NeoChatVoiceSpeedCheckTest(unittest.TestCase):
    # 責務: 読み上げ速度の範囲判定、境界値、型検査を確かめる
    def test_範囲内はok(self):
        for 値 in (0.5, 1.0, 2.0):
            with self.subTest(値=値):
                self.assertEqual(neo_chat_voice_speed_check(値), {"ok": True, "problems": []})

    def test_範囲外はproblemsに入る(self):
        for 値 in (0.4, 2.1):
            with self.subTest(値=値):
                結果 = neo_chat_voice_speed_check(値)
                self.assertFalse(結果["ok"])
                self.assertEqual(len(結果["problems"]), 1)

    def test_int_は型違いでTypeError(self):
        with self.assertRaises(TypeError):
            neo_chat_voice_speed_check(1)

    def test_型違いはTypeError(self):
        for 値 in (True, "1.0", None):
            with self.subTest(値=値):
                with self.assertRaises(TypeError):
                    neo_chat_voice_speed_check(値)

    def test_JSON風コメントが読める(self):
        ソース = pathlib.Path(__file__).with_name("neo_chat_voice_speed_check.py").read_text(encoding="utf-8").splitlines()
        行 = ソース[ソース.index("def neo_chat_voice_speed_check(speed):") - 1]
        self.assertIsInstance(json.loads(行[1:]), dict)


if __name__ == "__main__":
    unittest.main()
