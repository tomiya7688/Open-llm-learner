import unittest

from neo_char_ratio_check import ascii_ratio


class AsciiRatioTest(unittest.TestCase):
    # 正常系: 割合と表示の形を確認する

    def test_mixed_text_shows_ratio_and_percent(self):
        # 全 5 文字のうち ASCII は 3 文字（a, b, 空白）なので 3/5 = 0.6 → 60%
        self.assertEqual(ascii_ratio("ab 猫猫"), {"ratio": 0.6, "text": "ASCII 60%"})

    def test_all_ascii_is_one(self):
        self.assertEqual(ascii_ratio("abc"), {"ratio": 1.0, "text": "ASCII 100%"})

    def test_no_ascii_is_zero(self):
        self.assertEqual(ascii_ratio("猫犬"), {"ratio": 0.0, "text": "ASCII 0%"})

    # 境界値: 空文字と丸めを確認する

    def test_empty_string_is_zero(self):
        self.assertEqual(ascii_ratio(""), {"ratio": 0.0, "text": "ASCII 0%"})

    def test_percent_rounds_half_up(self):
        # 1 文字中 ASCII 1 文字 → 100%。2 文字中 1 文字 → 50%（.5 は切り上げ等の境界確認）
        self.assertEqual(ascii_ratio("a猫")["text"], "ASCII 50%")
        # 8 文字中 ASCII 3 文字 → 37.5% は 38% に切り上がる
        self.assertEqual(ascii_ratio("abc猫猫猫猫猫")["text"], "ASCII 38%")

    def test_code_127_is_ascii_and_128_is_not(self):
        self.assertEqual(ascii_ratio("\x7f")["ratio"], 1.0)
        self.assertEqual(ascii_ratio("\x80")["ratio"], 0.0)

    # 拒否系: 型違いを確認する

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            ascii_ratio(None)
        with self.assertRaises(TypeError):
            ascii_ratio(b"abc")


if __name__ == "__main__":
    unittest.main()
