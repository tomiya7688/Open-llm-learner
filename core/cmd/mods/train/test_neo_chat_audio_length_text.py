# 判断: 純粋関数。副作用なし。
import json
import os
import unittest

from neo_chat_audio_length_text import neo_chat_audio_length_text


class NeoChatAudioLengthTextTest(unittest.TestCase):
    # 正常系: 秒を m:ss にする（秒は 2 桁で埋める）
    def test_format(self):
        self.assertEqual(neo_chat_audio_length_text(0.0), "0:00")
        self.assertEqual(neo_chat_audio_length_text(5.0), "0:05")
        self.assertEqual(neo_chat_audio_length_text(65.0), "1:05")
        self.assertEqual(neo_chat_audio_length_text(600.0), "10:00")

    # 境界: 小数点以下は切り捨てる
    def test_fraction_is_truncated(self):
        self.assertEqual(neo_chat_audio_length_text(59.999), "0:59")
        self.assertEqual(neo_chat_audio_length_text(60.5), "1:00")

    # 整数の秒も数として受け付ける
    def test_int_accepted(self):
        self.assertEqual(neo_chat_audio_length_text(125), "2:05")

    # 異常系: 負の値、NaN、無限大は ValueError
    def test_value_error(self):
        for value in (-0.1, float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                neo_chat_audio_length_text(value)

    # 型違い: float・int 以外（bool を含む）は TypeError
    def test_type_error(self):
        for value in ("5", None, True, [1.0]):
            with self.assertRaises(TypeError):
                neo_chat_audio_length_text(value)

    # 公開関数の直前の JSON 風コメントが json.loads で読めること
    def test_comment_is_json(self):
        path = os.path.join(os.path.dirname(__file__), "neo_chat_audio_length_text.py")
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        index = lines.index("def neo_chat_audio_length_text(seconds: float) -> str:")
        data = json.loads(lines[index - 1][1:].strip())
        self.assertIn("責務", data)


if __name__ == "__main__":
    unittest.main()
