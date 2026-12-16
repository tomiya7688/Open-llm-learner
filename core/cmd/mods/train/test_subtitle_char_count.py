# subtitle_char_count（U4724）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"字幕の行数と表示時間の換算、拒否する入力を試験する"}}
import unittest

from subtitle_char_count import subtitle_chars_per_line


class SubtitleCharCountTest(unittest.TestCase):
    # {"責務":{"SubtitleCharCountTest":"subtitle_chars_per_line の換算結果と拒否する入力を試験する"}}

    # 試験名: 字幕の文の文字数を一行の文字数で割り、行数を切り上げる
    def test_divides_chars_by_line_length_and_rounds_lines_up(self):
        # 十文字を一行四文字で割ると三行（切り上げ）。表示時間は十文字÷四文字/秒で 2.5 秒
        self.assertEqual(subtitle_chars_per_line("あいうえおかきくけこ", 4), {"lines": 3, "seconds": 2.5})
        # 三文字は一行十文字に一行で収まり、表示時間は 0.75 秒を小数第一位に丸めて 0.8 秒
        self.assertEqual(subtitle_chars_per_line("abc", 10), {"lines": 1, "seconds": 0.8})

    # 前後の空白は文字数に数えない
    def test_ignores_surrounding_spaces(self):
        self.assertEqual(subtitle_chars_per_line("  ab  ", 2), {"lines": 1, "seconds": 0.5})

    # 空の文、文字列でない文、一行の文字数が 1 未満・整数でない値は拒否する
    def test_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            subtitle_chars_per_line("", 4)
        with self.assertRaises(ValueError):
            subtitle_chars_per_line("   ", 4)
        with self.assertRaises(ValueError):
            subtitle_chars_per_line(12, 4)
        with self.assertRaises(ValueError):
            subtitle_chars_per_line("abc", 0)
        with self.assertRaises(ValueError):
            subtitle_chars_per_line("abc", 2.5)
        with self.assertRaises(ValueError):
            subtitle_chars_per_line("abc", True)
