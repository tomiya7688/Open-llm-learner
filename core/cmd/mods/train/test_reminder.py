#!/usr/bin/env python3
# 予定の時刻の知らせ（U2101）の試験: 追加・時刻の順・通知済みの印・重複しない due・不正な入力・壊れた保存ファイル。
# {"責務":{"モジュール":"reminder.py の add・due・list_all が設計書 U2101 の仕様どおりに動くことを確かめる"},
#  "処理":["追加と一覧の順を確かめる","due が時刻順に返し、通知済みの印を付け、再度の due で重複しないことを確かめる","不正な時刻・空の文言・壊れた保存ファイルを ValueError にすることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"テストフォルダの中に一時フォルダを作り、終了時に消す（/tmp は使わない）"}}
import datetime
import json
import os
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent

import reminder  # noqa: E402


class ReminderTest(unittest.TestCase):
    # {"責務":{"ReminderTest":"リマインダーの登録と判定の試験"},"処理":["一時フォルダの中の保存ファイルで各関数を呼ぶ"],"引数":{},"戻り値":{},"副作用":{}}

    def setUp(self):
        # {"責務":{"setUp":"試験ごとに、テストフォルダの中に一時フォルダと保存ファイルの場所を用意する"},"処理":["TemporaryDirectory を作る（テストフォルダの中）","保存ファイルのパスを決める"],"引数":{},"戻り値":{"型":"なし"},"副作用":{"ファイル":"一時フォルダを作る"}}
        self._tmp = tempfile.TemporaryDirectory(dir=str(HERE))
        self.path = os.path.join(self._tmp.name, "reminders.json")

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["TemporaryDirectory を閉じて中身を消す"],"引数":{},"戻り値":{"型":"なし"},"副作用":{"ファイル":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def test_add_and_list_all_in_time_order(self):
        # {"責務":{"test_add_and_list_all_in_time_order":"追加した項目が時刻順に一覧へ出ることを確かめる"},"処理":["時刻を順不同で追加する","list_all が時刻順で、通知済みでないことを確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        reminder.add(self.path, "2026-05-01T11:00:00", "昼の薬")
        reminder.add(self.path, "2026-05-01T09:00:00", "朝の薬")
        items = reminder.list_all(self.path)
        self.assertEqual([i["text"] for i in items], ["朝の薬", "昼の薬"])
        self.assertTrue(all(i["notified"] is False for i in items))

    def test_add_returns_id_at_text(self):
        # {"責務":{"test_add_returns_id_at_text":"add の戻り値が id・at・text を持つことを確かめる"},"処理":["一件追加して戻り値を見る"],"引数":{},"戻り値":{},"副作用":{}}
        got = reminder.add(self.path, "2026-05-01T09:00:00", "  散歩  ")
        self.assertEqual(set(got), {"id", "at", "text"})
        self.assertEqual(got["at"], "2026-05-01T09:00:00")
        self.assertEqual(got["text"], "散歩")
        self.assertEqual(reminder.add(self.path, "2026-05-01T10:00:00", "買い物")["id"], got["id"] + 1)

    def test_due_returns_past_items_in_order_and_marks_them(self):
        # {"責務":{"test_due_returns_past_items_in_order_and_marks_them":"due が時刻を過ぎた項目を時刻順に返し、通知済みの印を保存することを確かめる"},"処理":["三件追加して 10:30 で due を呼ぶ","返った項目の順と、保存内容の通知済みの印を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        reminder.add(self.path, "2026-05-01T10:00:00", "B")
        reminder.add(self.path, "2026-05-01T09:00:00", "A")
        reminder.add(self.path, "2026-05-01T11:00:00", "C")
        now = datetime.datetime(2026, 5, 1, 10, 30, 0)
        hits = reminder.due(self.path, now)
        self.assertEqual([h["text"] for h in hits], ["A", "B"])
        by_text = {i["text"]: i["notified"] for i in reminder.list_all(self.path)}
        self.assertEqual(by_text, {"A": True, "B": True, "C": False})

    def test_due_does_not_repeat(self):
        # {"責務":{"test_due_does_not_repeat":"通知済みの項目が再度の due で返らないことを確かめる"},"処理":["due を二回呼び、二回目が空であることを確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        reminder.add(self.path, "2026-05-01T09:00:00", "A")
        now = "2026-05-01T10:00:00"
        self.assertEqual(len(reminder.due(self.path, now)), 1)
        self.assertEqual(reminder.due(self.path, now), [])
        self.assertEqual(reminder.due(self.path, "2026-12-31T23:59:59"), [])

    def test_due_includes_exact_time(self):
        # {"責務":{"test_due_includes_exact_time":"at と now が同じ時刻のとき、項目が返ることを確かめる"},"処理":["同時刻で due を呼ぶ"],"引数":{},"戻り値":{},"副作用":{}}
        reminder.add(self.path, "2026-05-01T10:00:00", "同時刻")
        self.assertEqual([h["text"] for h in reminder.due(self.path, "2026-05-01T10:00:00")], ["同時刻"])

    def test_past_time_is_accepted(self):
        # {"責務":{"test_past_time_is_accepted":"過去の時刻が登録でき、次の due で返ることを確かめる"},"処理":["過去の時刻を追加する","due で返ることを確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        reminder.add(self.path, "2000-01-01T00:00:00", "過去")
        self.assertEqual([h["text"] for h in reminder.due(self.path, "2026-01-01T00:00:00")], ["過去"])

    def test_invalid_time_is_rejected(self):
        # {"責務":{"test_invalid_time_is_rejected":"時刻の形式違い・存在しない日時・タイムゾーン付きを ValueError にすることを確かめる"},"処理":["不正な時刻を順に追加する"],"引数":{},"戻り値":{},"副作用":{}}
        bad = [
            "2026-05-01 09:00:00",
            "2026-05-01T09:00",
            "2026-05-01T09:00:00+09:00",
            "2026-13-01T09:00:00",
            "2026-02-30T09:00:00",
            "2026-05-01T09:00:00.5",
            None,
            20260501,
        ]
        for at in bad:
            with self.subTest(at=at), self.assertRaises(ValueError):
                reminder.add(self.path, at, "x")
        self.assertFalse(os.path.exists(self.path))

    def test_empty_and_long_text_is_rejected(self):
        # {"責務":{"test_empty_and_long_text_is_rejected":"空の文言と 201 文字以上を ValueError にし、200 文字は通ることを確かめる"},"処理":["空・空白のみ・201 文字を追加して例外を確かめる","200 文字は追加できることを確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        for text in ["", "   ", "あ" * 201, None]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                reminder.add(self.path, "2026-05-01T09:00:00", text)
        reminder.add(self.path, "2026-05-01T09:00:00", "あ" * 200)
        self.assertEqual(len(reminder.list_all(self.path)[0]["text"]), 200)

    def test_broken_file_is_not_overwritten(self):
        # {"責務":{"test_broken_file_is_not_overwritten":"壊れた保存ファイルで ValueError にし、内容を書き換えないことを確かめる"},"処理":["壊れた JSON を書く","add・due・list_all が ValueError になることを確かめる","ファイルの中身が変わらないことを確かめる"],"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダの保存ファイルを書く"}}
        broken = "{ this is not json"
        with open(self.path, "w", encoding="utf-8") as f:
            f.write(broken)
        with self.assertRaises(ValueError):
            reminder.add(self.path, "2026-05-01T09:00:00", "x")
        with self.assertRaises(ValueError):
            reminder.due(self.path, "2026-05-01T09:00:00")
        with self.assertRaises(ValueError):
            reminder.list_all(self.path)
        with open(self.path, encoding="utf-8") as f:
            self.assertEqual(f.read(), broken)

    def test_wrong_shape_is_rejected(self):
        # {"責務":{"test_wrong_shape_is_rejected":"JSON として読めても形が違う保存ファイルを ValueError にすることを確かめる"},"処理":["items が一覧でない・項目の型が違う内容を書く","list_all が ValueError になることを確かめる"],"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダの保存ファイルを書く"}}
        shapes = [
            {"items": 1},
            {"items": [{"id": 1, "at": "bad", "text": "x", "notified": False}]},
            {"items": [{"id": "1", "at": "2026-05-01T09:00:00", "text": "x", "notified": False}]},
            [1, 2],
        ]
        for shape in shapes:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(shape, f)
            with self.subTest(shape=shape), self.assertRaises(ValueError):
                reminder.list_all(self.path)

    def test_missing_file_reads_as_empty_and_is_not_created(self):
        # {"責務":{"test_missing_file_reads_as_empty_and_is_not_created":"保存ファイルが無いとき一覧と due は空で、ファイルを作らないことを確かめる"},"処理":["list_all と due を呼ぶ","ファイルが作られていないことを確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        self.assertEqual(reminder.list_all(self.path), [])
        self.assertEqual(reminder.due(self.path, "2026-05-01T09:00:00"), [])
        self.assertFalse(os.path.exists(self.path))

    def test_due_rejects_timezone_aware_now(self):
        # {"責務":{"test_due_rejects_timezone_aware_now":"タイムゾーン付きの now を ValueError にすることを確かめる"},"処理":["UTC 付きの datetime で due を呼ぶ"],"引数":{},"戻り値":{},"副作用":{}}
        aware = datetime.datetime(2026, 5, 1, 9, 0, tzinfo=datetime.timezone.utc)
        with self.assertRaises(ValueError):
            reminder.due(self.path, aware)


if __name__ == "__main__":
    unittest.main()
