#!/usr/bin/env python3
# MusicXML の音符から ABC 記法への変換（U3507）の試験: 音名・臨時記号・八度・長さの書き方、休符の z、不正な入力の拒否を確かめる。
# {"責務":{"MusicXmlToAbcTest":"to_abc が音符の辞書を ABC 記法にし、不正な入力を ValueError で拒否することを確かめる"},
#  "処理":["音名と八度の対応（中央の C、上の c、下の C,）を確かめる","臨時記号と長さ（分数・付点）の書き方を確かめる","休符の z と音符の連結を確かめる","型・範囲・分数の不正を ValueError で拒否することを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import musicxml_to_abc  # noqa: E402


# 試験用の音符を作る。musicxml_read の出力と同じ欄（step・alter・octave・duration・rest）を持つ
def _note(step, octave, duration, alter=0):
    return {"step": step, "alter": alter, "octave": octave, "duration": duration, "rest": False}


# 試験用の休符を作る（音名は持たない）
def _rest(duration):
    return {"step": None, "alter": None, "octave": None, "duration": duration, "rest": True}


class MusicXmlToAbcTest(unittest.TestCase):
    # {"責務":{"test_pitch_by_octave":"八度 4 の C が ABC の C、八度 5 が c、八度 3 が C, になることを確かめる"},"処理":["八度 3・4・5 の C を変換する","期待する ABC と一致することを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_pitch_by_octave(self):
        self.assertEqual(musicxml_to_abc.to_abc([_note("C", 4, 1)]), "C")
        self.assertEqual(musicxml_to_abc.to_abc([_note("C", 5, 1)]), "c")
        self.assertEqual(musicxml_to_abc.to_abc([_note("C", 3, 1)]), "C,")
        self.assertEqual(musicxml_to_abc.to_abc([_note("C", 6, 1)]), "c'")

    # {"責務":{"test_accidentals":"臨時記号 ^ ^^ _ __ が音名の前に付くことを確かめる"},"処理":["シャープ・ダブルシャープ・フラット・ダブルフラットの音を変換する","期待する文字列と一致することを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_accidentals(self):
        self.assertEqual(musicxml_to_abc.to_abc([_note("F", 4, 1, alter=1)]), "^F")
        self.assertEqual(musicxml_to_abc.to_abc([_note("C", 4, 1, alter=2)]), "^^C")
        self.assertEqual(musicxml_to_abc.to_abc([_note("B", 5, 2, alter=-1)]), "_b2")
        self.assertEqual(musicxml_to_abc.to_abc([_note("E", 4, 1, alter=-2)]), "__E")

    # {"責務":{"test_alter_none_means_natural":"alter が None の時は臨時記号なしとして扱うことを確かめる（境界）"},"処理":["alter を None にした音符を変換する","臨時記号の無い音名になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_alter_none_means_natural(self):
        note = {"step": "G", "alter": None, "octave": 4, "duration": 1, "rest": False}
        self.assertEqual(musicxml_to_abc.to_abc([note]), "G")

    # {"責務":{"test_lengths":"四分音符を 1 とする長さが、ABC の 2・/2・3/2・3/4 の表記になることを確かめる"},"処理":["二分・八分・付点四分・付点八分の長さを変換する","期待する表記と一致することを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_lengths(self):
        self.assertEqual(musicxml_to_abc.to_abc([_note("C", 4, 2)]), "C2")
        self.assertEqual(musicxml_to_abc.to_abc([_note("C", 4, 0.5)]), "C/2")
        self.assertEqual(musicxml_to_abc.to_abc([_note("C", 4, 1.5)]), "C3/2")
        self.assertEqual(musicxml_to_abc.to_abc([_note("C", 4, 0.75)]), "C3/4")

    # {"責務":{"test_rest_is_z":"休符は音名を使わず z と長さで書かれることを確かめる"},"処理":["休符（長さ 1 と 2）を変換する","z と長さの表記になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_rest_is_z(self):
        self.assertEqual(musicxml_to_abc.to_abc([_rest(1)]), "z")
        self.assertEqual(musicxml_to_abc.to_abc([_rest(2)]), "z2")

    # {"責務":{"test_sequence_concatenates":"音符と休符を並べた列が、順番どおりに空白なしで連結されることを確かめる"},"処理":["C、休符、^F/2、_b2 の列を変換する","一つの文字列として期待どおりになることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_sequence_concatenates(self):
        notes = [_note("C", 4, 1), _rest(1), _note("F", 4, 0.5, alter=1), _note("B", 5, 2, alter=-1)]
        self.assertEqual(musicxml_to_abc.to_abc(notes), "Cz^F/2_b2")

    # {"責務":{"test_empty_list_gives_empty_string":"音符が無い列は空文字になることを確かめる（境界）"},"処理":["空の列を変換する","空文字になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_empty_list_gives_empty_string(self):
        self.assertEqual(musicxml_to_abc.to_abc([]), "")
        self.assertEqual(musicxml_to_abc.to_abc(()), "")

    # {"責務":{"test_octave_boundaries":"八度の範囲の両端 0 と 9 が受け付けられることを確かめる（境界）"},"処理":["八度 0 と 9 の音符を変換する","範囲の内として変換されることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_octave_boundaries(self):
        self.assertEqual(musicxml_to_abc.to_abc([_note("C", 0, 1)]), "C,,,,")
        self.assertEqual(musicxml_to_abc.to_abc([_note("C", 9, 1)]), "c''''")

    # {"責務":{"test_reject_bad_step_and_octave":"音名の不正と八度の範囲外を ValueError で拒否することを確かめる"},"処理":["音名を H と CD にする","八度を 10 と -1 にする","どれも ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_reject_bad_step_and_octave(self):
        with self.assertRaises(ValueError):
            musicxml_to_abc.to_abc([_note("H", 4, 1)])
        with self.assertRaises(ValueError):
            musicxml_to_abc.to_abc([_note("CD", 4, 1)])
        with self.assertRaises(ValueError):
            musicxml_to_abc.to_abc([_note("C", 10, 1)])
        with self.assertRaises(ValueError):
            musicxml_to_abc.to_abc([_note("C", -1, 1)])

    # {"責務":{"test_reject_bad_alter":"四分音などの小数の alter と、範囲外の alter を ValueError で拒否することを確かめる"},"処理":["alter を 0.5 と 3 にする","どちらも ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_reject_bad_alter(self):
        with self.assertRaises(ValueError):
            musicxml_to_abc.to_abc([_note("C", 4, 1, alter=0.5)])
        with self.assertRaises(ValueError):
            musicxml_to_abc.to_abc([_note("C", 4, 1, alter=3)])

    # {"責務":{"test_reject_bad_duration":"0・負の数・無限大・分数で表せない長さ（1/3）を ValueError で拒否することを確かめる（境界）"},"処理":["長さを 0、-1、inf、1/3 の近似値にする","どれも ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_reject_bad_duration(self):
        for bad in (0, -1, float("inf"), 1 / 3):
            with self.subTest(duration=bad):
                with self.assertRaises(ValueError):
                    musicxml_to_abc.to_abc([_note("C", 4, bad)])

    # {"責務":{"test_reject_bool_and_string_values":"bool・文字列の長さと八度、rest の型違いを ValueError で拒否することを確かめる"},"処理":["長さに True、八度に True、長さに文字列を入れる","rest に文字列を入れる","どれも ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_reject_bool_and_string_values(self):
        with self.assertRaises(ValueError):
            musicxml_to_abc.to_abc([_note("C", 4, True)])
        with self.assertRaises(ValueError):
            musicxml_to_abc.to_abc([_note("C", True, 1)])
        with self.assertRaises(ValueError):
            musicxml_to_abc.to_abc([_note("C", 4, "1")])
        with self.assertRaises(ValueError):
            musicxml_to_abc.to_abc([{"step": "C", "alter": 0, "octave": 4, "duration": 1, "rest": "yes"}])

    # {"責務":{"test_reject_bad_container":"音符の列でない入力と、辞書でない音符を ValueError で拒否することを確かめる"},"処理":["文字列・辞書を列として渡す","辞書でない要素を含む列を渡す","どれも ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_reject_bad_container(self):
        with self.assertRaises(ValueError):
            musicxml_to_abc.to_abc("C D E")
        with self.assertRaises(ValueError):
            musicxml_to_abc.to_abc({"step": "C"})
        with self.assertRaises(ValueError):
            musicxml_to_abc.to_abc([_note("C", 4, 1), "D"])


if __name__ == "__main__":
    unittest.main()
