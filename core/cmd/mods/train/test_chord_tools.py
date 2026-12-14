#!/usr/bin/env python3
# 和音の記号の部品の試験: 構成音、移調の往復、表記の拒否、未知の種類と半音数の検査を確かめる。
# {"責務":{"ChordToolsTest":"和音の記号の部品が表どおりに動き、不正な入力を拒否することを確かめる"},
#  "処理":["構成音の並びを確かめる","移調の往復と負の半音数を確かめる","フラット表記・未知の音名・種類・半音数の拒否を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chord_tools  # noqa: E402


# {"責務":{"ChordToolsTest":"和音の記号の部品の試験"},"処理":["構成音・移調・拒否の順に確かめる"],"引数":[],"戻り値":[],"副作用":{}}
class ChordToolsTest(unittest.TestCase):

    def test_chord_notes_for_each_quality(self):
        # {"責務":{"test_chord_notes_for_each_quality":"五つの種類それぞれの構成音の並びを確かめる"},"処理":["長三和音と短三和音を確かめる","属七と長七と短七を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(chord_tools.chord_notes("C", ""), ["C", "E", "G"])
        self.assertEqual(chord_tools.chord_notes("A", "m"), ["A", "C", "E"])
        self.assertEqual(chord_tools.chord_notes("G", "7"), ["G", "B", "D", "F"])
        self.assertEqual(chord_tools.chord_notes("C", "maj7"), ["C", "E", "G", "B"])
        self.assertEqual(chord_tools.chord_notes("D", "m7"), ["D", "F", "A", "C"])

    def test_chord_notes_wraps_past_b(self):
        # {"責務":{"test_chord_notes_wraps_past_b":"音名が B を越えて先頭に戻る時の綴りを確かめる"},"処理":["B の和音が C# と F# を含むことを確かめる","G# の短三和音が B を含むことを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(chord_tools.chord_notes("B", ""), ["B", "D#", "F#"])
        self.assertEqual(chord_tools.chord_notes("G#", "m"), ["G#", "B", "D#"])

    def test_transpose_round_trip_returns_original(self):
        # {"責務":{"test_transpose_round_trip_returns_original":"移調して戻すと元の根音と種類に戻ることを確かめる"},"処理":["各根音を +5 して -5 し、元に戻ることを確かめる","種類ごとに往復を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        for root in chord_tools.PITCH_NAMES:
            for quality in ("", "m", "7", "maj7", "m7"):
                up = chord_tools.transpose_chord(root, quality, 5)
                back = chord_tools.transpose_chord(up["root"], up["quality"], -5)
                self.assertEqual(back["root"], root)
                self.assertEqual(back["quality"], quality)

    def test_transpose_display_and_quality_are_kept(self):
        # {"責務":{"test_transpose_display_and_quality_are_kept":"移調後の根音・種類・表示文の値を確かめる"},"処理":["C の長三和音を +2 する","B の短七を +1 する（12 で繰り上がる）"],"引数":[],"戻り値":[],"副作用":{}}
        result = chord_tools.transpose_chord("C", "", 2)
        self.assertEqual(result, {"root": "D", "quality": "", "display": "D"})
        result = chord_tools.transpose_chord("B", "m7", 1)
        self.assertEqual(result, {"root": "C", "quality": "m7", "display": "Cm7"})

    def test_transpose_reduces_out_of_range_semitones(self):
        # {"責務":{"test_transpose_reduces_out_of_range_semitones":"-11〜11 の範囲外の半音数を 12 で割った余りで扱うことを確かめる"},"処理":["+12 と 0 が同じ結果になることを確かめる","-12 と 0 が同じ結果になることを確かめる","+14 と +2 が同じ結果になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(chord_tools.transpose_chord("F#", "7", 12), chord_tools.transpose_chord("F#", "7", 0))
        self.assertEqual(chord_tools.transpose_chord("F#", "7", -12), chord_tools.transpose_chord("F#", "7", 0))
        self.assertEqual(chord_tools.transpose_chord("A", "m", 14), chord_tools.transpose_chord("A", "m", 2))

    def test_flat_names_are_rejected(self):
        # {"責務":{"test_flat_names_are_rejected":"フラット表記の音名を ValueError で拒否することを確かめる"},"処理":["根音の Bb と Eb を確かめる","移調の根音に Db を渡した時を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            chord_tools.chord_notes("Bb", "")
        with self.assertRaises(ValueError):
            chord_tools.chord_notes("Eb", "m")
        with self.assertRaises(ValueError):
            chord_tools.transpose_chord("Db", "7", 1)

    def test_unknown_root_and_quality_raise(self):
        # {"責務":{"test_unknown_root_and_quality_raise":"未知の音名・未知の種類・文字列でない値を ValueError にすることを確かめる"},"処理":["H や空白付きの音名を拒否する","表に無い種類 dim や None を拒否する","音名と種類が文字列でない時を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            chord_tools.chord_notes("H", "")
        with self.assertRaises(ValueError):
            chord_tools.chord_notes(" C", "")
        with self.assertRaises(ValueError):
            chord_tools.chord_notes("C", "dim")
        with self.assertRaises(ValueError):
            chord_tools.transpose_chord("C", "sus4", 3)
        with self.assertRaises(ValueError):
            chord_tools.chord_notes("C", None)
        with self.assertRaises(ValueError):
            chord_tools.chord_notes(None, "m")

    def test_semitones_must_be_integer(self):
        # {"責務":{"test_semitones_must_be_integer":"半音数が整数でない時（bool・小数・文字）を ValueError にすることを確かめる"},"処理":["True と 1.0 を拒否する","文字列の \"2\" を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            chord_tools.transpose_chord("C", "", True)
        with self.assertRaises(ValueError):
            chord_tools.transpose_chord("C", "", 1.0)
        with self.assertRaises(ValueError):
            chord_tools.transpose_chord("C", "", "2")


if __name__ == "__main__":
    unittest.main()
