#!/usr/bin/env python3
# 点字の出力（braille.to_braille）の試験。清音・濁音・拗音・促音・長音・数字（数符つき）・空文字・未対応文字の拒否・長さの上限を確かめる。
# {"責務":{"BrailleTest":"仮名と数字の点字変換が表どおりであり、対応しない入力を拒否することを確かめる"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import braille  # noqa: E402


# 試験用の点字の一マス（点の番号の並びから、U+2800 からの文字を作る）。braille の内部には頼らず、ここで独立に書く。
def cell(*dots):
    bits = 0
    for d in dots:
        bits |= 1 << (d - 1)
    return chr(0x2800 + bits)


class BrailleTest(unittest.TestCase):
    # {"責務":{"test_seion":"清音（ひらがなの基本の五十音）が、決めた点の組み合わせになることを確かめる"}}
    def test_seion(self):
        self.assertEqual(braille.to_braille("あ"), cell(1))
        self.assertEqual(braille.to_braille("い"), cell(1, 2))
        self.assertEqual(braille.to_braille("か"), cell(1, 6))
        self.assertEqual(braille.to_braille("ん"), cell(1, 2, 3, 4, 6))
        self.assertEqual(braille.to_braille("あかさ"), cell(1) + cell(1, 6) + cell(1, 3))

    # {"責務":{"test_dakuten":"濁音と半濁音が、元の仮名の前に濁点符・半濁点符を付けた二マスになることを確かめる"}}
    def test_dakuten(self):
        self.assertEqual(braille.to_braille("が"), cell(4, 5) + cell(1, 6))
        self.assertEqual(braille.to_braille("ぱ"), cell(6) + cell(3, 5))
        self.assertEqual(braille.to_braille("ば"), cell(4, 5) + cell(3, 5))

    # {"責務":{"test_youon":"拗音（小書きのゃゅょ）が、小書き符の後に元の仮名を並べることを確かめる"}}
    def test_youon(self):
        self.assertEqual(braille.to_braille("きゃ"), cell(1, 2, 6) + cell(4, 6) + cell(2, 6))
        self.assertEqual(braille.to_braille("ぁ"), cell(4, 6) + cell(1))

    # {"責務":{"test_sokuon":"促音の「っ」が一マスになることを確かめる"}}
    def test_sokuon(self):
        self.assertEqual(braille.to_braille("あっ"), cell(1) + cell(3, 6))

    # {"責務":{"test_choon":"長音の「ー」が一マスになり、カタカナはカタカナ符を付けることを確かめる"}}
    def test_choon(self):
        self.assertEqual(braille.to_braille("ー"), cell(2, 5, 6))
        self.assertEqual(braille.to_braille("アー"), cell(4, 5, 6) + cell(1) + cell(2, 5, 6))

    # {"責務":{"test_katakana":"カタカナが、同じ形のひらがなの点字にカタカナ符を付けたものになることを確かめる"}}
    def test_katakana(self):
        self.assertEqual(braille.to_braille("カ"), cell(4, 5, 6) + cell(1, 6))
        self.assertEqual(braille.to_braille("ガ"), cell(4, 5, 6) + cell(4, 5) + cell(1, 6))

    # {"責務":{"test_digits":"数字が、並びの先頭に一度だけ数符を付けた a〜j の点字になることを確かめる"}}
    def test_digits(self):
        self.assertEqual(braille.to_braille("12"), cell(3, 4, 5, 6) + cell(1) + cell(1, 2))
        self.assertEqual(braille.to_braille("0"), cell(3, 4, 5, 6) + cell(2, 4, 5))
        self.assertEqual(braille.to_braille("1あ1"), cell(3, 4, 5, 6) + cell(1) + cell(1) + cell(3, 4, 5, 6) + cell(1))

    # {"責務":{"test_empty":"空の入力は空の文字列を返すことを確かめる"}}
    def test_empty(self):
        self.assertEqual(braille.to_braille(""), "")

    # {"責務":{"test_unsupported_rejected":"対応しない文字は、その文字を含む ValueError になることを確かめる"}}
    def test_unsupported_rejected(self):
        for bad in ["A", "漢", "!", " ", "ヴ", "\n"]:
            with self.subTest(char=bad):
                with self.assertRaises(ValueError) as ctx:
                    braille.to_braille(bad)
                # エラーの文には、拒否した文字が「'文字'」の形で含まれる
                self.assertIn(f"'{bad}'", str(ctx.exception))

    # {"責務":{"test_error_names_char":"エラーの文に、拒否した文字そのものが含まれることを確かめる"}}
    def test_error_names_char(self):
        with self.assertRaises(ValueError) as ctx:
            braille.to_braille("あ漢")
        self.assertIn("漢", str(ctx.exception))

    # {"責務":{"test_length_limit":"上限の文字数までは変換し、一文字超えると ValueError になることを確かめる"}}
    def test_length_limit(self):
        ok = "あ" * braille.MAX_LENGTH
        self.assertEqual(len(braille.to_braille(ok)), braille.MAX_LENGTH)
        with self.assertRaises(ValueError):
            braille.to_braille("あ" * (braille.MAX_LENGTH + 1))

    # {"責務":{"test_non_string_rejected":"文字列でない入力は TypeError になることを確かめる"}}
    def test_non_string_rejected(self):
        with self.assertRaises(TypeError):
            braille.to_braille(12)

    # {"責務":{"test_output_range":"対応する全文字の出力が点字の範囲（U+2800〜U+28FF）に収まることを確かめる"}}
    def test_output_range(self):
        for ch in braille.supported_chars():
            for out in braille.to_braille(ch):
                self.assertTrue(0x2800 <= ord(out) <= 0x28FF, ch)

    # {"責務":{"test_supported_chars":"対応する文字の一覧に、仮名・数字・長音が含まれ、ヴが含まれないことを確かめる"}}
    def test_supported_chars(self):
        chars = braille.supported_chars()
        for ch in "あんがぱきゃっーアー0123456789":
            self.assertIn(ch, chars)
        self.assertNotIn("ヴ", chars)
        self.assertNotIn("A", chars)

    # {"責務":{"test_cells_unique":"仮名の基本の表の点の組み合わせが互いに重ならず、記号とも重ならないことを確かめる"}}
    def test_cells_unique(self):
        sets = [tuple(v) for v in braille.BASE.values()]
        marks = [braille.DAKUTEN_SIGN, braille.HANDAKUTEN_SIGN, braille.SMALL_SIGN,
                 braille.SOKUON, braille.LONG_VOWEL, braille.KATAKANA_SIGN, braille.DIGIT_SIGN]
        sets += [tuple(m) for m in marks]
        self.assertEqual(len(sets), len(set(sets)))


if __name__ == "__main__":
    unittest.main()
