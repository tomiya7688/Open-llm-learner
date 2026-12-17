# tah_difficulty_stats の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"難しさの二つの測り方、既定の測り方、空の文字列や不正な測り方の拒否を試験する"}}
import unittest

from tah_difficulty_stats import difficulty


class DifficultyTest(unittest.TestCase):
    # {"責務":{"DifficultyTest":"difficulty の値と拒否する入力を試験する"}}

    # 既定は chars_per_word で、語の文字数の平均を返す
    def test_default_is_chars_per_word(self):
        result = difficulty("a bb ccc")
        self.assertEqual(result, {"score": 2.0, "method": "chars_per_word"})

    # unique_char_ratio は文字の種類数÷文字数を返す
    def test_unique_char_ratio(self):
        result = difficulty("aabb", method="unique_char_ratio")
        self.assertEqual(result, {"score": 0.5, "method": "unique_char_ratio"})

    # 空白だけを含む文字列は語が無いので拒否する（境界）
    def test_rejects_whitespace_only(self):
        with self.assertRaises(ValueError):
            difficulty("   ")

    # 空文字列は拒否する
    def test_rejects_empty_string(self):
        with self.assertRaises(ValueError):
            difficulty("")

    # 対応しない測り方は拒否する
    def test_rejects_unknown_method(self):
        with self.assertRaises(ValueError):
            difficulty("abc", method="perplexity")

    # 文字列でない入力は TypeError にする
    def test_rejects_non_string(self):
        with self.assertRaises(TypeError):
            difficulty(123)


if __name__ == "__main__":
    unittest.main()
