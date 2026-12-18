import unittest

from neo_line_count_text_u8450 import line_count_text


class TestLineCountText(unittest.TestCase):
    # 正常系: 空は 0 行、それ以外は改行数+1

    def test_空文字は0行(self):
        self.assertEqual(line_count_text(""), "0 行")

    def test_改行なしは1行(self):
        self.assertEqual(line_count_text("abc"), "1 行")

    def test_改行1つは2行(self):
        self.assertEqual(line_count_text("a\nb"), "2 行")

    def test_改行3つは4行(self):
        self.assertEqual(line_count_text("a\nb\nc\nd"), "4 行")

    def test_末尾改行は行を増やす(self):
        self.assertEqual(line_count_text("a\n"), "2 行")

    def test_改行だけは2行(self):
        self.assertEqual(line_count_text("\n"), "2 行")

    def test_空白だけは1行(self):
        self.assertEqual(line_count_text("   "), "1 行")

    def test_日本語の複数行(self):
        self.assertEqual(line_count_text("あ\nい\nう"), "3 行")

    # 異常系: 型違い

    def test_int_は_TypeError(self):
        with self.assertRaises(TypeError):
            line_count_text(3)

    def test_None_は_TypeError(self):
        with self.assertRaises(TypeError):
            line_count_text(None)

    def test_リストは_TypeError(self):
        with self.assertRaises(TypeError):
            line_count_text(["a", "b"])

    def test_bytesは_TypeError(self):
        with self.assertRaises(TypeError):
            line_count_text(b"a\nb")

    def test_bool_は_TypeError(self):
        with self.assertRaises(TypeError):
            line_count_text(True)

    def test_float_は_TypeError(self):
        with self.assertRaises(TypeError):
            line_count_text(1.5)


if __name__ == "__main__":
    unittest.main()
