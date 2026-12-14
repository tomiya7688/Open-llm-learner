#!/usr/bin/env python3
# 字幕の書き出し（SRT）の試験: 基本の出力、時刻の書式（ミリ秒）、不正な区間の拒否、空の一覧。
# {"責務":{"test_srt_out":"to_srt が SRT の書式を作り、不正な区間を ValueError で拒否することを確かめる"},
#  "処理":["基本の出力を確かめる","時刻のミリ秒と時・分の繰り上がりを確かめる","不正な区間の拒否を確かめる","空の一覧を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{}}

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import srt_out  # noqa: E402


class SrtOutTest(unittest.TestCase):
    # {"責務":{"SrtOutTest":"字幕の書き出しの試験"},"処理":["基本・時刻・拒否・空の一覧を確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_basic_output(self):
        # {"責務":{"test_basic_output":"番号・時刻・本文・空行の形で二区間を書き出すことを確かめる"},"処理":["二区間を変換する","期待の文字列と比べる"],"引数":{},"戻り値":{},"副作用":{}}
        cues = [
            {"start": 1.0, "end": 2.5, "text": "こんにちは"},
            {"start": 3, "end": 4, "text": "Hello"},
        ]
        expected = (
            "1\n00:00:01,000 --> 00:00:02,500\nこんにちは\n"
            "\n"
            "2\n00:00:03,000 --> 00:00:04,000\nHello\n"
        )
        self.assertEqual(srt_out.to_srt(cues), expected)

    def test_time_format_milliseconds(self):
        # {"責務":{"test_time_format_milliseconds":"ミリ秒の丸めと時・分・秒の桁を確かめる"},"処理":["0.0005 秒の丸め","1 時間を超える時刻の書式を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        cues = [{"start": 0.0, "end": 0.001, "text": "a"}]
        self.assertIn("00:00:00,000 --> 00:00:00,001", srt_out.to_srt(cues))
        cues = [{"start": 3661.123, "end": 3725.9, "text": "b"}]
        self.assertIn("01:01:01,123 --> 01:02:05,900", srt_out.to_srt(cues))

    def test_numbering_starts_at_one(self):
        # {"責務":{"test_numbering_starts_at_one":"番号が 1 から順に振られることを確かめる"},"処理":["三区間を変換する","番号の行を数える"],"引数":{},"戻り値":{},"副作用":{}}
        cues = [{"start": i, "end": i + 1, "text": "本文"} for i in range(3)]
        lines = srt_out.to_srt(cues).split("\n")
        self.assertEqual([l for l in lines if l.isdigit()], ["1", "2", "3"])

    def test_end_before_start_rejected(self):
        # {"責務":{"test_end_before_start_rejected":"終了が開始より前の区間を拒否することを確かめる"},"処理":["終了が前の区間を渡す","ValueError を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        with self.assertRaises(ValueError):
            srt_out.to_srt([{"start": 2.0, "end": 1.0, "text": "x"}])

    def test_negative_time_rejected(self):
        # {"責務":{"test_negative_time_rejected":"負の時刻を拒否することを確かめる"},"処理":["開始が負の区間を渡す","終了が負の区間を渡す","ValueError を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        with self.assertRaises(ValueError):
            srt_out.to_srt([{"start": -1.0, "end": 1.0, "text": "x"}])
        with self.assertRaises(ValueError):
            srt_out.to_srt([{"start": 0.0, "end": -0.5, "text": "x"}])

    def test_empty_text_rejected(self):
        # {"責務":{"test_empty_text_rejected":"空の本文（空白だけを含む）を拒否することを確かめる"},"処理":["空の本文の区間を渡す","空白だけの本文の区間を渡す","ValueError を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        with self.assertRaises(ValueError):
            srt_out.to_srt([{"start": 0.0, "end": 1.0, "text": ""}])
        with self.assertRaises(ValueError):
            srt_out.to_srt([{"start": 0.0, "end": 1.0, "text": "   "}])

    def test_invalid_cue_shapes_rejected(self):
        # {"責務":{"test_invalid_cue_shapes_rejected":"鍵の欠け・数値でない時刻・真偽値の時刻を拒否することを確かめる"},"処理":["本文の鍵が無い区間を渡す","文字列の時刻を渡す","真偽値の時刻を渡す","ValueError を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        with self.assertRaises(ValueError):
            srt_out.to_srt([{"start": 0.0, "end": 1.0}])
        with self.assertRaises(ValueError):
            srt_out.to_srt([{"start": "0", "end": 1.0, "text": "x"}])
        with self.assertRaises(ValueError):
            srt_out.to_srt([{"start": True, "end": 1.0, "text": "x"}])

    def test_empty_list(self):
        # {"責務":{"test_empty_list":"区間が無い時に空の文字列を返すことを確かめる"},"処理":["空の一覧を変換する","空の文字列と比べる"],"引数":{},"戻り値":{},"副作用":{}}
        self.assertEqual(srt_out.to_srt([]), "")


if __name__ == "__main__":
    unittest.main()
