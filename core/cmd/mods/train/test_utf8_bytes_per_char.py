import unittest

from utf8_bytes_per_char import utf8_bytes_per_char


class Utf8BytesPerCharTest(unittest.TestCase):
    # 正常な例: 文字種ごとの平均バイト数と全体の平均を確かめる
    def test_normal_cases(self):
        result = utf8_bytes_per_char("あ")
        self.assertIsInstance(result, dict)
        self.assertEqual(result["avg_bytes"], {"hiragana": 3.0})
        self.assertEqual(result["counts"], {"hiragana": 1})
        self.assertEqual(result["overall"], 3.0)

        result = utf8_bytes_per_char("A é 漢")
        self.assertEqual(result["avg_bytes"], {"latin": 1.5, "kanji": 3.0})
        self.assertEqual(result["counts"], {"latin": 2, "kanji": 1})
        # A(1 バイト) + é(2) + 漢(3) = 6 バイト、3 文字で平均 2.0
        self.assertAlmostEqual(result["overall"], 2.0)

        result = utf8_bytes_per_char("😀")
        self.assertEqual(result["avg_bytes"], {"symbol": 4.0})

    # 壊れた例: 文字列以外は TypeError になる
    def test_broken_cases(self):
        with self.assertRaises(TypeError):
            utf8_bytes_per_char(None)
        with self.assertRaises(TypeError):
            utf8_bytes_per_char(["あ"])

    # 空の入力: 空文字や空白だけは文字種の辞書が空で、全体の平均は 0.0
    def test_empty_input(self):
        for text in ("", "   \n"):
            result = utf8_bytes_per_char(text)
            self.assertEqual(result, {"avg_bytes": {}, "counts": {}, "overall": 0.0})


if __name__ == "__main__":
    unittest.main()
