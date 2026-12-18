# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_stream_chunk_text import neo_chat_stream_chunk_text


class NeoChatStreamChunkTextTest(unittest.TestCase):
    # 正常系: 数を「断片 N 個」の形にする
    def test_format(self):
        self.assertEqual(neo_chat_stream_chunk_text(3), "断片 3 個")

    # 境界: 0 個は有効、負の値は ValueError
    def test_boundary(self):
        self.assertEqual(neo_chat_stream_chunk_text(0), "断片 0 個")
        with self.assertRaises(ValueError):
            neo_chat_stream_chunk_text(-1)

    # 型エラー: bool、浮動小数、文字列は TypeError
    def test_type_error(self):
        for count in [True, 1.0, "3"]:
            with self.assertRaises(TypeError):
                neo_chat_stream_chunk_text(count)


if __name__ == "__main__":
    unittest.main()
