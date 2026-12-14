#!/usr/bin/env python3
# 予定の ICS 書き出し（U2104）の試験: 基本の出力・文字の逃がし・行の折り返し・空の一覧・不正な入力・UID の安定。
# {"責務":{"モジュール":"ics_export.py の to_ics が設計書 U2104 の仕様どおりに動くことを確かめる"},
#  "処理":["基本の VCALENDAR と VEVENT の行を確かめる","文字の逃がしと折り返しを、戻す処理で元に戻ることを確かめる","空の一覧・不正な入力・UID の安定を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{}}
import datetime
import unittest

import ics_export

NOW = datetime.datetime(2026, 1, 1, 0, 0, 0)


def _unfold(ics):
    # {"責務":{"_unfold":"折り返された ICS の文字列を、論理行に戻す（試験用）"},"処理":["CRLF と続く空白を取り除く"],"引数":{"ics":"ICS の文字列"},"戻り値":{"型":"文字列"},"副作用":{}}
    return ics.replace("\r\n ", "")


def _lines(ics):
    # {"責務":{"_lines":"ICS の文字列を、論理行の一覧にする（試験用）"},"処理":["折り返しを戻し、CRLF で分ける"],"引数":{"ics":"ICS の文字列"},"戻り値":{"型":"文字列の一覧"},"副作用":{}}
    return _unfold(ics).split("\r\n")[:-1]


class IcsExportTest(unittest.TestCase):
    # {"責務":{"IcsExportTest":"ICS 書き出しの試験"},"処理":["to_ics の出力を行の単位で確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_basic_vcalendar_and_vevent(self):
        # {"責務":{"test_basic_vcalendar_and_vevent":"基本の出力の形と値を確かめる"},"処理":["予定 1 件の出力の行を確かめる"],"引数":{},"戻り値":{"型":"なし"},"副作用":{}}
        ics = ics_export.to_ics([{"at": "2026-03-01T09:00:00", "text": "会議"}], NOW)
        self.assertTrue(ics.endswith("\r\n"))
        lines = _lines(ics)
        self.assertEqual(lines[0], "BEGIN:VCALENDAR")
        self.assertEqual(lines[1], "VERSION:2.0")
        self.assertEqual(lines[-1], "END:VCALENDAR")
        self.assertIn("BEGIN:VEVENT", lines)
        self.assertIn("DTSTART:20260301T090000", lines)
        self.assertIn("DTSTAMP:20260101T000000Z", lines)
        self.assertIn("SUMMARY:会議", lines)
        self.assertEqual(sum(1 for line in lines if line.startswith("UID:")), 1)

    def test_escape_comma_semicolon_backslash_newline(self):
        # {"責務":{"test_escape_comma_semicolon_backslash_newline":"カンマ・セミコロン・バックスラッシュ・改行の逃がしを確かめる"},"処理":["SUMMARY の値が規則どおりに逃げていることを確かめる"],"引数":{},"戻り値":{"型":"なし"},"副作用":{}}
        text = "a,b;c\\d\ne"
        ics = ics_export.to_ics([{"at": "2026-03-01T09:00:00", "text": text}], NOW)
        self.assertIn("SUMMARY:a\\,b\\;c\\\\d\\ne", _lines(ics))

    def test_crlf_in_text_is_one_escaped_newline(self):
        # {"責務":{"test_crlf_in_text_is_one_escaped_newline":"CRLF が一つの \\n になることを確かめる"},"処理":["CRLF を含む文言の SUMMARY を確かめる"],"引数":{},"戻り値":{"型":"なし"},"副作用":{}}
        ics = ics_export.to_ics([{"at": "2026-03-01T09:00:00", "text": "一\r\n二"}], NOW)
        self.assertIn("SUMMARY:一\\n二", _lines(ics))

    def test_long_lines_are_folded_to_75_octets(self):
        # {"責務":{"test_long_lines_are_folded_to_75_octets":"長い行が 75 オクテット以下に折られ、戻すと元に戻ることを確かめる"},"処理":["ASCII と日本語の長い文言で出力を作る","物理行の長さを確かめ、折り返しを戻して元の文言と比べる"],"引数":{},"戻り値":{"型":"なし"},"副作用":{}}
        text = "a" * 120 + "あ" * 60
        ics = ics_export.to_ics([{"at": "2026-03-01T09:00:00", "text": text}], NOW)
        for physical in ics.split("\r\n")[:-1]:
            self.assertLessEqual(len(physical.encode("utf-8")), 75)
        # 文字の途中で割らないことを、行ごとの UTF-8 の復号で確かめる
        for physical in ics.split("\r\n")[:-1]:
            physical.encode("utf-8").decode("utf-8")
        self.assertIn("SUMMARY:" + text, _unfold(ics))
        self.assertGreater(ics.count("\r\n "), 0)

    def test_empty_list_gives_calendar_without_events(self):
        # {"責務":{"test_empty_list_gives_calendar_without_events":"空の一覧で VEVENT の無い VCALENDAR を返すことを確かめる"},"処理":["空の一覧の出力を確かめる"],"引数":{},"戻り値":{"型":"なし"},"副作用":{}}
        ics = ics_export.to_ics([], NOW)
        lines = _lines(ics)
        self.assertEqual(lines[0], "BEGIN:VCALENDAR")
        self.assertEqual(lines[-1], "END:VCALENDAR")
        self.assertNotIn("BEGIN:VEVENT", lines)

    def test_events_are_sorted_by_time(self):
        # {"責務":{"test_events_are_sorted_by_time":"VEVENT が時刻の順に並ぶことを確かめる"},"処理":["逆順の入力から DTSTART の順を確かめる"],"引数":{},"戻り値":{"型":"なし"},"副作用":{}}
        items = [
            {"at": "2026-03-02T09:00:00", "text": "後"},
            {"at": "2026-03-01T09:00:00", "text": "前"},
        ]
        lines = _lines(ics_export.to_ics(items, NOW))
        starts = [line for line in lines if line.startswith("DTSTART:")]
        self.assertEqual(starts, ["DTSTART:20260301T090000", "DTSTART:20260302T090000"])

    def test_invalid_time_is_rejected(self):
        # {"責務":{"test_invalid_time_is_rejected":"時刻の形式違い・存在しない日時・型違いを ValueError にすることを確かめる"},"処理":["不正な at を並べて例外を確かめる"],"引数":{},"戻り値":{"型":"なし"},"副作用":{}}
        bad = [
            "2026/03/01 09:00:00",
            "2026-02-30T10:00:00",
            "2026-03-01 09:00:00",
            "2026-03-01T09:00",
            "",
            None,
        ]
        for at in bad:
            with self.subTest(at=at):
                with self.assertRaises(ValueError):
                    ics_export.to_ics([{"at": at, "text": "x"}], NOW)

    def test_empty_text_is_rejected(self):
        # {"責務":{"test_empty_text_is_rejected":"空の文言と形の違う予定を ValueError にすることを確かめる"},"処理":["空白だけの文言・キーの無い辞書・辞書でない要素を確かめる"],"引数":{},"戻り値":{"型":"なし"},"副作用":{}}
        for item in [{"at": "2026-03-01T09:00:00", "text": ""},
                     {"at": "2026-03-01T09:00:00", "text": "   "},
                     {"at": "2026-03-01T09:00:00"},
                     "2026-03-01T09:00:00"]:
            with self.subTest(item=item):
                with self.assertRaises(ValueError):
                    ics_export.to_ics([item], NOW)

    def test_bad_container_and_now_are_rejected(self):
        # {"責務":{"test_bad_container_and_now_are_rejected":"一覧でない入力と now の型違いを ValueError にすることを確かめる"},"処理":["items と now の不正な型を確かめる"],"引数":{},"戻り値":{"型":"なし"},"副作用":{}}
        with self.assertRaises(ValueError):
            ics_export.to_ics("2026-03-01T09:00:00", NOW)
        with self.assertRaises(ValueError):
            ics_export.to_ics([], "2026-01-01T00:00:00")

    def test_same_input_gives_same_uid(self):
        # {"責務":{"test_same_input_gives_same_uid":"同じ at と text で UID が同じになり、now が違っても変わらないことを確かめる"},"処理":["同じ入力を二回、別の now で出力して UID を比べる","文言を変えると UID が変わることを確かめる"],"引数":{},"戻り値":{"型":"なし"},"副作用":{}}
        item = {"at": "2026-03-01T09:00:00", "text": "会議"}
        first = _lines(ics_export.to_ics([item], NOW))
        second = _lines(ics_export.to_ics([item], NOW + datetime.timedelta(days=5)))
        uid_first = [line for line in first if line.startswith("UID:")]
        uid_second = [line for line in second if line.startswith("UID:")]
        self.assertEqual(uid_first, uid_second)
        other = _lines(ics_export.to_ics([{"at": "2026-03-01T09:00:00", "text": "別"}], NOW))
        self.assertNotEqual(uid_first, [line for line in other if line.startswith("UID:")])

    def test_duplicate_entries_are_written_once(self):
        # {"責務":{"test_duplicate_entries_are_written_once":"同じ予定が二つあっても VEVENT は一つになることを確かめる"},"処理":["同一の予定を二件入れて VEVENT の数を数える"],"引数":{},"戻り値":{"型":"なし"},"副作用":{}}
        item = {"at": "2026-03-01T09:00:00", "text": "会議"}
        lines = _lines(ics_export.to_ics([item, dict(item)], NOW))
        self.assertEqual(lines.count("BEGIN:VEVENT"), 1)

    def test_aware_now_is_converted_to_utc(self):
        # {"責務":{"test_aware_now_is_converted_to_utc":"タイムゾーン付きの now が UTC の DTSTAMP になることを確かめる"},"処理":["+09:00 の now を渡し、DTSTAMP を確かめる"],"引数":{},"戻り値":{"型":"なし"},"副作用":{}}
        tz = datetime.timezone(datetime.timedelta(hours=9))
        now = datetime.datetime(2026, 1, 1, 9, 0, 0, tzinfo=tz)
        lines = _lines(ics_export.to_ics([{"at": "2026-03-01T09:00:00", "text": "x"}], now))
        self.assertIn("DTSTAMP:20260101T000000Z", lines)


if __name__ == "__main__":
    unittest.main()
