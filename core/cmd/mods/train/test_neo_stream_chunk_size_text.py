import unittest

from neo_stream_chunk_size_text import neo_stream_chunk_size_text


class NeoStreamChunkSizeTextTest(unittest.TestCase):
    # 正常系: 文字数の表示を確認する

    def test_empty_string_is_zero(self):
        self.assertEqual(neo_stream_chunk_size_text(""), "0 文字受信")

    def test_ascii_count(self):
        self.assertEqual(neo_stream_chunk_size_text("abc"), "3 文字受信")

    def test_japanese_count_is_by_character(self):
        self.assertEqual(neo_stream_chunk_size_text("こんにちは"), "5 文字受信")

    def test_space_and_newline_are_counted(self):
        self.assertEqual(neo_stream_chunk_size_text("a b\n"), "4 文字受信")

    def test_emoji_is_one_code_point(self):
        self.assertEqual(neo_stream_chunk_size_text("🙂"), "1 文字受信")

    def test_long_text(self):
        self.assertEqual(neo_stream_chunk_size_text("x" * 1000), "1000 文字受信")

    def test_mixed_text(self):
        self.assertEqual(neo_stream_chunk_size_text("Neo学習"), "5 文字受信")

    def test_single_character(self):
        self.assertEqual(neo_stream_chunk_size_text("字"), "1 文字受信")

    # 異常系: 型違いを確認する

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_stream_chunk_size_text(None)

    def test_rejects_int(self):
        with self.assertRaises(TypeError):
            neo_stream_chunk_size_text(3)

    def test_rejects_bytes(self):
        with self.assertRaises(TypeError):
            neo_stream_chunk_size_text(b"abc")

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            neo_stream_chunk_size_text(["a", "b"])

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            neo_stream_chunk_size_text(True)

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            neo_stream_chunk_size_text(1.5)

    def test_rejects_dict(self):
        with self.assertRaises(TypeError):
            neo_stream_chunk_size_text({"a": 1})

    def test_rejects_bytearray(self):
        with self.assertRaises(TypeError):
            neo_stream_chunk_size_text(bytearray(b"ab"))


if __name__ == "__main__":
    unittest.main()
