# score_transpose（U3311）の単体試験。標準ライブラリの unittest のみを使う。
# {"責務":{"module":"移調関数の正しさ（音名・八度・MIDI 番号・休符とヘッダの扱い・拒否する入力）を確かめる"},
#  "処理":["音名の移調と異名同音の表記を確かめる","小文字と ' , の八度を確かめる","休符・小節線・ヘッダの保持を確かめる","アクセント、範囲外、型の誤りが拒否されることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},"エラー":{"なし":"試験の失敗は unittest が報告する"}}
import unittest

from score_transpose import transpose_abc


# {"責務":{"TransposeAbcTest":"transpose_abc の正常系と拒否系を試験する"},
#  "処理":["各試験メソッドが 1 つの性質を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},"エラー":{"なし":"失敗は assert で報告する"}}
class TransposeAbcTest(unittest.TestCase):

    # {"責務":{"test_cdef_plus_two":"CDEF を +2 で移調すると D E ^F G になる"},
    #  "処理":["移調後の文字列と音符の一覧（音名と MIDI 番号）を確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},"エラー":{"なし":"失敗は assert で報告する"}}
    def test_cdef_plus_two(self):
        # F+2 は G（自然音）、E+2 は F# なので ^F になる
        result = transpose_abc("CDEF", 2)
        self.assertEqual(result["abc"], "DE^FG")
        self.assertEqual([n["pitch"] for n in result["notes"]], ["D", "E", "F", "G"])
        self.assertEqual([n["midi"] for n in result["notes"]], [62, 64, 66, 67])

    # {"責務":{"test_no_shift_keeps_pitches":"0 の移調では MIDI 番号が変わらない"},
    #  "処理":["CDEFGABc の MIDI 番号を確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},"エラー":{"なし":"失敗は assert で報告する"}}
    def test_no_shift_keeps_pitches(self):
        result = transpose_abc("CDEFGABc", 0)
        self.assertEqual([n["midi"] for n in result["notes"]], [60, 62, 64, 65, 67, 69, 71, 72])

    # {"責務":{"test_lowercase_and_octave_marks":"小文字と ' , の八度と MIDI 番号が正しい"},
    #  "処理":["c, c', C, C,, の八度と MIDI 番号を確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},"エラー":{"なし":"失敗は assert で報告する"}}
    def test_lowercase_and_octave_marks(self):
        self.assertEqual(transpose_abc("c", 0)["notes"], [{"pitch": "C", "octave": 1, "midi": 72}])
        self.assertEqual(transpose_abc("c'", 0)["notes"], [{"pitch": "C", "octave": 2, "midi": 84}])
        self.assertEqual(transpose_abc("C,", 0)["notes"], [{"pitch": "C", "octave": -1, "midi": 48}])
        self.assertEqual(transpose_abc("C,,", 0)["notes"], [{"pitch": "C", "octave": -2, "midi": 36}])

    # {"責務":{"test_octave_marks_are_canonical":"' を付けた大文字は、小文字の表記に直る"},
    #  "処理":["C' が c と同じ音（八度 1）になる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},"エラー":{"なし":"失敗は assert で報告する"}}
    def test_octave_marks_are_canonical(self):
        result = transpose_abc("C'", 0)
        self.assertEqual(result["abc"], "c")
        self.assertEqual(result["notes"], [{"pitch": "C", "octave": 1, "midi": 72}])

    # {"責務":{"test_wrap_up_across_octave":"B を +1 すると、一つ上の C（c）になる"},
    #  "処理":["B +1 の音名・八度・文字を確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},"エラー":{"なし":"失敗は assert で報告する"}}
    def test_wrap_up_across_octave(self):
        result = transpose_abc("B", 1)
        self.assertEqual(result["abc"], "c")
        self.assertEqual(result["notes"], [{"pitch": "C", "octave": 1, "midi": 72}])

    # {"責務":{"test_wrap_down_across_octave":"C を -1 すると、一つ下の B（B,）になる"},
    #  "処理":["C -1 の音名・八度・文字を確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},"エラー":{"なし":"失敗は assert で報告する"}}
    def test_wrap_down_across_octave(self):
        result = transpose_abc("C", -1)
        self.assertEqual(result["abc"], "B,")
        self.assertEqual(result["notes"], [{"pitch": "B", "octave": -1, "midi": 59}])

    # {"責務":{"test_rest_bar_and_header_kept":"休符・小節線・空白・ヘッダは保たれ、音だけが移調される"},
    #  "処理":["ヘッダ行を含む文字列を +1 で移調し、期待する文字列と比べる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},"エラー":{"なし":"失敗は assert で報告する"}}
    def test_rest_bar_and_header_kept(self):
        text = "X:1\nT:Test\nM:4/4\nL:1/4\nK:C\nz C | D\n"
        result = transpose_abc(text, 1)
        self.assertEqual(result["abc"], "X:1\nT:Test\nM:4/4\nL:1/4\nK:C\nz ^C | ^D\n")
        self.assertEqual([n["pitch"] for n in result["notes"]], ["C", "D"])
        self.assertEqual([n["midi"] for n in result["notes"]], [61, 63])

    # {"責務":{"test_header_letters_are_not_notes":"ヘッダ行の英字（K:G など）は音として数えない"},
    #  "処理":["K: の行に音名に見える文字があっても notes に入らないことを確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},"エラー":{"なし":"失敗は assert で報告する"}}
    def test_header_letters_are_not_notes(self):
        result = transpose_abc("K:G\nA", 0)
        self.assertEqual(result["notes"], [{"pitch": "A", "octave": 0, "midi": 69}])
        self.assertEqual(result["abc"], "K:G\nA")

    # {"責務":{"test_empty_text":"空の文字列は空の結果になる"},
    #  "処理":["空の文字列を移調する"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},"エラー":{"なし":"失敗は assert で報告する"}}
    def test_empty_text(self):
        self.assertEqual(transpose_abc("", 5), {"notes": [], "abc": ""})

    # {"責務":{"test_accent_rejected":"アクセント記号（^ _ =）の付いた音は ValueError になる"},
    #  "処理":["^C、_D、=E、途中に含む文字列を移調し、ValueError を確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},"エラー":{"ValueError":"試験の対象"}}
    def test_accent_rejected(self):
        for text in ["^C", "_D", "=E", "C ^D"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    transpose_abc(text, 0)

    # {"責務":{"test_unsupported_character_rejected":"長さや連符など未対応の文字は ValueError になる"},
    #  "処理":["C2（音の長さ）と単独の ' を移調し、ValueError を確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},"エラー":{"ValueError":"試験の対象"}}
    def test_unsupported_character_rejected(self):
        for text in ["C2", "'C", "Q"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    transpose_abc(text, 0)

    # {"責務":{"test_semitone_range":"半音数 -24 から 24 は通り、その外は ValueError になる"},
    #  "処理":["境界の値と、外側の値を移調する"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},"エラー":{"ValueError":"試験の対象"}}
    def test_semitone_range(self):
        transpose_abc("C", 24)
        transpose_abc("C", -24)
        for value in [25, -25, 100]:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    transpose_abc("C", value)

    # {"責務":{"test_semitone_type_rejected":"bool・小数・文字列の半音数は TypeError になる"},
    #  "処理":["True、1.0、\"2\" を半音数に渡す"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},"エラー":{"TypeError":"試験の対象"}}
    def test_semitone_type_rejected(self):
        for value in [True, False, 1.0, "2", None]:
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    transpose_abc("C", value)

    # {"責務":{"test_text_type_rejected":"text が str でない場合は TypeError になる"},
    #  "処理":["None と bytes を text に渡す"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},"エラー":{"TypeError":"試験の対象"}}
    def test_text_type_rejected(self):
        for value in [None, b"C"]:
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    transpose_abc(value, 0)


if __name__ == "__main__":
    unittest.main()
