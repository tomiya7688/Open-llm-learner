# V4133 点字・ABC 楽譜の不正入力（未知の記号）の試験。外部通信はしない。
import unittest

import braille as br
import score_transpose as st


# {"責務":{"BrailleAbcBoundaryTest":"点字変換と ABC 移調が未知の記号を ValueError で拒否し、対応する入力は受理することを確かめる"}}
class BrailleAbcBoundaryTest(unittest.TestCase):
    # {"責務":{"test_braille_empty_and_digit_sign":"空文字は空の点字になり、数字は並びごとに数符が一つ付くことを確かめる"},
    #  "処理":["空文字の変換結果が空文字になること、2 桁の数字が 1 桁より 1 字（数符の分）長くなることを確かめる"],"引数":{},"戻り値":[]}
    def test_braille_empty_and_digit_sign(self):
        self.assertEqual(br.to_braille(""), "")
        self.assertEqual(len(br.to_braille("12")), len(br.to_braille("1")) + 1)

    # {"責務":{"test_braille_unknown_symbols_rejected":"点字の表にない記号（漢字・記号・ASCII の英字）は ValueError になることを確かめる"},
    #  "処理":["漢字、音符の記号 ♪、ASCII の英字 A を入れた入力を拒否することを確かめる"],"引数":{},"戻り値":[]}
    def test_braille_unknown_symbols_rejected(self):
        for bad in ("漢字", "♪", "A", "あ漢"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    br.to_braille(bad)

    # {"責務":{"test_braille_unknown_not_in_supported_list":"対応する文字の一覧に未知の記号が含まれないことを確かめる"},
    #  "処理":["supported_chars の結果に漢字と ♪ が無く、数字の 0 が含まれることを確かめる"],"引数":{},"戻り値":[]}
    def test_braille_unknown_not_in_supported_list(self):
        chars = br.supported_chars()
        self.assertNotIn("漢", chars)
        self.assertNotIn("♪", chars)
        self.assertIn("0", chars)

    # {"責務":{"test_abc_unknown_rhythm_symbol_rejected":"ABC の長さ・連符などの未対応記号（数字、/、>）は ValueError になることを確かめる"},
    #  "処理":["C2、C/、C>D を移調し、それぞれ ValueError になることを確かめる"],"引数":{},"戻り値":[]}
    def test_abc_unknown_rhythm_symbol_rejected(self):
        for bad in ("C2", "C/", "C>D"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    st.transpose_abc(bad, 0)

    # {"責務":{"test_abc_unknown_decoration_rejected":"アクセント記号・装飾記号（^・!）と音名以外の文字（L・漢字）は ValueError になることを確かめる"},
    #  "処理":["^C、!trill!C、L、漢 を移調し、それぞれ ValueError になることを確かめる"],"引数":{},"戻り値":[]}
    def test_abc_unknown_decoration_rejected(self):
        for bad in ("^C", "C!trill!D", "L", "漢"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    st.transpose_abc(bad, 0)

    # {"責務":{"test_abc_header_and_known_notes_accepted":"ヘッダー行と音名・休符・小節線だけの楽譜は受理されることを確かめる"},
    #  "処理":["X:1 と K:C の行に続く C z | D を移調 0 で受理し、音名が 2 つ数えられることを確かめる"],"引数":{},"戻り値":[]}
    def test_abc_header_and_known_notes_accepted(self):
        got = st.transpose_abc("X:1\nK:C\nC z | D", 0)
        self.assertEqual(len(got["notes"]), 2)


if __name__ == "__main__":
    unittest.main()
