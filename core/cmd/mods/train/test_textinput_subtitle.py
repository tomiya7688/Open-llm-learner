#!/usr/bin/env python3
# 字幕（.srt・.vtt）と CSV（.csv）の入力（U1601・U1602）の試験。種類の判定、字幕の本文だけを残す規則、CSV の中身が変わらないことを確かめる。
# {"責務":{"TextInputSubtitleTest":"字幕と CSV の入力の規則を確かめる"},
#  "処理":["拡張子の種類を見る","CSV の中身が変わらないことを見る","字幕の見本の本文を見る","WEBVTT・NOTE・タグ・番号・時刻が残らないことを見る","UTF-8 でない字幕を拒否することを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import textinput  # noqa: E402


class TextInputSubtitleTest(unittest.TestCase):
    # {"責務":{"TextInputSubtitleTest":"字幕と CSV の入力の規則を確かめる"},"処理":["種類と揃えを見る"],"引数":[],"戻り値":[]}

    def test_csv_and_subtitle_extensions_map_to_kinds(self):
        # CSV は text、字幕（大文字の拡張子も含む）は subtitle になる
        self.assertEqual(textinput.accepted_kind("table/data.csv"), "text")
        self.assertEqual(textinput.accepted_kind("a.srt"), "subtitle")
        self.assertEqual(textinput.accepted_kind("a.vtt"), "subtitle")
        self.assertEqual(textinput.accepted_kind("a.SRT"), "subtitle")

    def test_csv_is_unchanged(self):
        # CSV は中身を変えない（カンマも改行もそのまま）
        raw = "名前,値\r\n\"a,b\",  1 \r\n".encode("utf-8")
        self.assertEqual(textinput.normalize(raw, textinput.accepted_kind("x.csv")), raw)

    def test_subtitle_sample_keeps_only_body(self):
        # 番号と時刻を除き、タグを取った本文が改行で結ばれる
        src = "1\n00:00:01,000 --> 00:00:02,000\nこんにちは\n\n2\n00:00:03,000 --> 00:00:04,000\n<i>元気？</i>\n"
        out = textinput.normalize(src.encode("utf-8"), "subtitle")
        self.assertEqual(out, "こんにちは\n元気？\n".encode("utf-8"))

    def test_webvtt_header_and_note_are_dropped(self):
        # WEBVTT の見出しと NOTE の段落は本文ではないので消える
        src = ("WEBVTT\n\nNOTE 翻訳者のメモ\n注釈が続く\n\n"
               "00:00:01.000 --> 00:00:02.000 align:start\n<c.color>本文</c>\n")
        out = textinput.normalize(src.encode("utf-8"), "subtitle").decode("utf-8")
        self.assertEqual(out, "本文\n")
        self.assertNotIn("WEBVTT", out)
        self.assertNotIn("注釈", out)

    def test_tags_are_removed_and_crlf_is_normalized(self):
        # タグは取り、CRLF と BOM も揃える
        src = b"\xef\xbb\xbf00:00:01,000 --> 00:00:02,000\r\n<i>\xe4\xb8\x80</i> <b>\xe4\xba\x8c</b>\r\n"
        out = textinput.normalize(src, "subtitle")
        self.assertEqual(out, "一 二\n".encode("utf-8"))

    def test_no_number_or_timing_line_remains(self):
        # 番号だけの行と -->（時刻）を含む行は一つも残らない
        src = "1\n00:00:01,000 --> 00:00:02,000\nA\n\n2\n00:00:03,000 --> 00:00:04,000\n3\nB\n"
        out = textinput.normalize(src.encode("utf-8"), "subtitle").decode("utf-8")
        for line in out.split("\n"):
            self.assertNotIn("-->", line)
            self.assertFalse(line.isdigit(), line)
        self.assertEqual(out, "A\nB\n")  # 数字だけの本文の行も番号と同じく捨てる

    def test_non_utf8_subtitle_is_refused(self):
        # UTF-8 でない字幕は UnicodeDecodeError にする（呼び出し側で入力の誤りにする）
        with self.assertRaises(UnicodeDecodeError):
            textinput.normalize(b"1\n00:00:01,000 --> 00:00:02,000\n\xff\xfe\n", "subtitle")


if __name__ == "__main__":
    unittest.main()
