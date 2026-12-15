# MusicXML の音符の読み取り（musicxml_read.py）の試験（U3501）。音符と休符の読み取り、不正な入力の拒否を確かめる。
import unittest

import musicxml_read


# 最小の score-partwise の形を作る。notes_xml は measure の中に入れる note 要素の列。
def _doc(notes_xml, parts_xml=None):
    if parts_xml is None:
        parts_xml = '<part id="P1"><measure number="1">%s</measure></part>' % notes_xml
    return ('<?xml version="1.0" encoding="UTF-8"?>'
            '<score-partwise version="3.1"><part-list/>%s</score-partwise>' % parts_xml)


# {"責務":{"ReadNotesTest":"MusicXML の音符・休符の読み取りと、不正な入力の ValueError を確かめる"}}
class ReadNotesTest(unittest.TestCase):

    # {"責務":{"test_pitch_and_duration":"音名・オクターブ・長さが辞書に正しく入ることを確かめる"}}
    def test_pitch_and_duration(self):
        xml = _doc('<note><pitch><step>C</step><octave>4</octave></pitch><duration>2</duration></note>')
        self.assertEqual(musicxml_read.read_notes(xml), [
            {"step": "C", "alter": 0, "octave": 4, "duration": 2.0, "rest": False}])

    # {"責務":{"test_alter_sharp_and_flat":"シャープ・フラットの alter が整数で入ることを確かめる"}}
    def test_alter_sharp_and_flat(self):
        xml = _doc('<note><pitch><step>F</step><alter>1</alter><octave>5</octave></pitch><duration>1</duration></note>'
                   '<note><pitch><step>B</step><alter>-1</alter><octave>3</octave></pitch><duration>1</duration></note>')
        out = musicxml_read.read_notes(xml)
        self.assertEqual(out[0]["alter"], 1)
        self.assertEqual(out[1]["alter"], -1)

    # {"責務":{"test_rest_has_no_pitch":"休符が rest True になり、step と octave が None になることを確かめる"}}
    def test_rest_has_no_pitch(self):
        xml = _doc('<note><rest/><duration>1</duration></note>')
        self.assertEqual(musicxml_read.read_notes(xml), [
            {"step": None, "alter": 0, "octave": None, "duration": 1.0, "rest": True}])

    # {"責務":{"test_order_follows_measures":"measure の順、note の順に出現順で並ぶことを確かめる"}}
    def test_order_follows_measures(self):
        xml = _doc('', parts_xml=(
            '<part id="P1">'
            '<measure number="1"><note><pitch><step>C</step><octave>4</octave></pitch><duration>1</duration></note></measure>'
            '<measure number="2"><note><pitch><step>D</step><octave>4</octave></pitch><duration>1</duration></note>'
            '<note><rest/><duration>1</duration></note></measure>'
            '</part>'))
        steps = [n["step"] for n in musicxml_read.read_notes(xml)]
        self.assertEqual(steps, ["C", "D", None])

    # {"責務":{"test_only_first_part_is_read":"二つ目の part の音符が読まれないことを確かめる"}}
    def test_only_first_part_is_read(self):
        xml = _doc('', parts_xml=(
            '<part id="P1"><measure number="1"><note><pitch><step>C</step><octave>4</octave></pitch><duration>1</duration></note></measure></part>'
            '<part id="P2"><measure number="1"><note><pitch><step>G</step><octave>3</octave></pitch><duration>1</duration></note></measure></part>'))
        out = musicxml_read.read_notes(xml)
        self.assertEqual([n["step"] for n in out], ["C"])

    # {"責務":{"test_grace_note_without_duration":"grace 音符は duration が無くても読め、長さが 0 になることを確かめる"}}
    def test_grace_note_without_duration(self):
        xml = _doc('<note><grace/><pitch><step>E</step><octave>4</octave></pitch></note>')
        out = musicxml_read.read_notes(xml)
        self.assertEqual(out[0]["duration"], 0.0)

    # {"責務":{"test_no_notes_gives_empty_list":"measure に音符が無ければ空の列を返すことを確かめる"}}
    def test_no_notes_gives_empty_list(self):
        self.assertEqual(musicxml_read.read_notes(_doc('')), [])

    # {"責務":{"test_invalid_xml_raises":"壊れた XML が ValueError になることを確かめる"}}
    def test_invalid_xml_raises(self):
        with self.assertRaises(ValueError):
            musicxml_read.read_notes("<score-partwise><part>")

    # {"責務":{"test_non_string_raises":"文字列でない入力が ValueError になることを確かめる"}}
    def test_non_string_raises(self):
        with self.assertRaises(ValueError):
            musicxml_read.read_notes(None)

    # {"責務":{"test_wrong_root_raises":"score-timewise など別のルートが ValueError になることを確かめる"}}
    def test_wrong_root_raises(self):
        with self.assertRaises(ValueError):
            musicxml_read.read_notes("<score-timewise/>")

    # {"責務":{"test_missing_part_raises":"part が無ければ ValueError になることを確かめる"}}
    def test_missing_part_raises(self):
        with self.assertRaises(ValueError):
            musicxml_read.read_notes('<score-partwise version="3.1"><part-list/></score-partwise>')

    # {"責務":{"test_missing_measure_raises":"measure が無い part が ValueError になることを確かめる"}}
    def test_missing_measure_raises(self):
        with self.assertRaises(ValueError):
            musicxml_read.read_notes('<score-partwise><part id="P1"/></score-partwise>')

    # {"責務":{"test_missing_duration_raises":"duration が無い音符が ValueError になることを確かめる"}}
    def test_missing_duration_raises(self):
        xml = _doc('<note><pitch><step>C</step><octave>4</octave></pitch></note>')
        with self.assertRaises(ValueError):
            musicxml_read.read_notes(xml)

    # {"責務":{"test_missing_octave_raises":"octave が無い音符が ValueError になることを確かめる"}}
    def test_missing_octave_raises(self):
        xml = _doc('<note><pitch><step>C</step></pitch><duration>1</duration></note>')
        with self.assertRaises(ValueError):
            musicxml_read.read_notes(xml)

    # {"責務":{"test_missing_pitch_raises":"休符でなく pitch も無い音符が ValueError になることを確かめる"}}
    def test_missing_pitch_raises(self):
        xml = _doc('<note><duration>1</duration></note>')
        with self.assertRaises(ValueError):
            musicxml_read.read_notes(xml)

    # {"責務":{"test_bad_step_raises":"step が A から G 以外の時に ValueError になることを確かめる"}}
    def test_bad_step_raises(self):
        xml = _doc('<note><pitch><step>H</step><octave>4</octave></pitch><duration>1</duration></note>')
        with self.assertRaises(ValueError):
            musicxml_read.read_notes(xml)

    # {"責務":{"test_zero_duration_raises":"長さが 0 の通常の音符が ValueError になることを確かめる"}}
    def test_zero_duration_raises(self):
        xml = _doc('<note><pitch><step>C</step><octave>4</octave></pitch><duration>0</duration></note>')
        with self.assertRaises(ValueError):
            musicxml_read.read_notes(xml)


# {"責務":{"ReadNotesInvalidInputTest":"空の文字列・音符の無い part・duration の無い音符・知らない step が ValueError になることを確かめる"}}
class ReadNotesInvalidInputTest(unittest.TestCase):

    # {"責務":{"test_empty_string_raises":"空の文字列が ValueError になることを確かめる"}}
    def test_empty_string_raises(self):
        with self.assertRaises(ValueError):
            musicxml_read.read_notes("")

    # {"責務":{"test_whitespace_only_raises":"空白だけの文字列が ValueError になることを確かめる"}}
    def test_whitespace_only_raises(self):
        with self.assertRaises(ValueError):
            musicxml_read.read_notes("   \n")

    # {"責務":{"test_empty_part_raises":"音符の無い空の part（measure が無い）が ValueError になることを確かめる"}}
    def test_empty_part_raises(self):
        xml = '<score-partwise version="3.1"><part-list/><part id="P1"/></score-partwise>'
        with self.assertRaises(ValueError):
            musicxml_read.read_notes(xml)

    # {"責務":{"test_rest_without_duration_raises":"duration の無い休符（grace でない）が ValueError になることを確かめる"}}
    def test_rest_without_duration_raises(self):
        xml = _doc('<note><rest/></note>')
        with self.assertRaises(ValueError):
            musicxml_read.read_notes(xml)

    # {"責務":{"test_unknown_step_raises":"A から G の一字でない step（小文字・空・二文字・数字）が ValueError になることを確かめる"}}
    def test_unknown_step_raises(self):
        for step in ("c", "H", "Do", "", "1"):
            with self.subTest(step=step):
                xml = _doc('<note><pitch><step>%s</step><octave>4</octave></pitch><duration>1</duration></note>' % step)
                with self.assertRaises(ValueError):
                    musicxml_read.read_notes(xml)


if __name__ == "__main__":
    unittest.main()
