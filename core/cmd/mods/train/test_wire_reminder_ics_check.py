# wire_reminder_check と wire_ics_export_check の試験（unittest）。正常系（追加・判定・一覧・ICS）、params の型違い（TypeError）、
# 必須キー欠落・型違い・未知の操作（ValueError）、時刻と文言の誤り（reminder・ics_export の ValueError の伝達）、OP_NAME の値を確かめる。
# {"責務":{"モジュール":"二つの wire の run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["reminder の add・due・list_all の正常系を一時フォルダで確かめる","不正な action・path・キーの欠落と型違いが ValueError になることを確かめる","params が dict でない時に TypeError になることを確かめる","ICS が VCALENDAR になり、now の形式違いが ValueError になることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"一時フォルダの中にだけ保存ファイルを作り、終了時に消す"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import datetime
import os
import tempfile
import unittest

import wire_ics_export_check as ics_wire
import wire_reminder_check as rem_wire


# {"責務":"一時フォルダの中の保存ファイルのパスを作る補助","処理":["TemporaryDirectory の下に reminders.json のパスを作る"],"引数":{"folder":"一時フォルダの名前"},"戻り値":{"型":"str","内容":"保存ファイルのパス"},"副作用":{"ファイル":"なし"},"エラー":{}}
def _path(folder: str) -> str:
    # 保存フォルダを試験の一時フォルダに差し替え、画面から来る名前だけを返す
    rem_wire._STORE_DIR = folder
    return "reminders.json"


class TestWireReminderCheck(unittest.TestCase):
    # {"責務":"reminder の wire の run と OP_NAME を確かめる","処理":["各試験は独立した一時フォルダで行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"一時フォルダだけ"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: add は登録した辞書（id・at・text）を result に包んで返す
    def test_add_returns_registered_entry(self):
        with tempfile.TemporaryDirectory() as folder:
            out = rem_wire.run({"action": "add", "path": _path(folder), "at": "2026-12-24T09:00:00", "text": "資源ごみ"})
            self.assertEqual(out, {"result": {"id": 1, "at": "2026-12-24T09:00:00", "text": "資源ごみ"}})

    # 正常系: due は時刻を過ぎた未通知の項目だけを返し、二度目の due では返さない
    def test_due_returns_past_items_once(self):
        with tempfile.TemporaryDirectory() as folder:
            path = _path(folder)
            rem_wire.run({"action": "add", "path": path, "at": "2026-12-24T09:00:00", "text": "資源ごみ"})
            rem_wire.run({"action": "add", "path": path, "at": "2026-12-25T09:00:00", "text": "燃えるごみ"})
            first = rem_wire.run({"action": "due", "path": path, "now": "2026-12-24T10:00:00"})
            self.assertEqual(first, {"result": [{"id": 1, "at": "2026-12-24T09:00:00", "text": "資源ごみ"}]})
            second = rem_wire.run({"action": "due", "path": path, "now": "2026-12-24T10:00:00"})
            self.assertEqual(second, {"result": []})

    # 正常系: list_all は通知済みを含む全件を時刻順に返す
    def test_list_all_returns_all_items_in_order(self):
        with tempfile.TemporaryDirectory() as folder:
            path = _path(folder)
            rem_wire.run({"action": "add", "path": path, "at": "2026-12-25T09:00:00", "text": "後"})
            rem_wire.run({"action": "add", "path": path, "at": "2026-12-24T09:00:00", "text": "先"})
            out = rem_wire.run({"action": "list_all", "path": path})
            self.assertEqual([item["text"] for item in out["result"]], ["先", "後"])
            self.assertIn("notified", out["result"][0])

    # 異常系: 未知の action と空の path は ValueError
    def test_unknown_action_and_empty_path_raise_value_error(self):
        with self.assertRaises(ValueError):
            rem_wire.run({"action": "remove", "path": "x.json"})
        with self.assertRaises(ValueError):
            rem_wire.run({"action": "list_all", "path": "  "})

    # 異常系: action や path が無い・型違いは ValueError
    def test_missing_or_wrong_typed_keys_raise_value_error(self):
        with self.assertRaises(ValueError):
            rem_wire.run({"path": "x.json"})
        with self.assertRaises(ValueError):
            rem_wire.run({"action": "list_all"})
        with self.assertRaises(ValueError):
            rem_wire.run({"action": 1, "path": "x.json"})
        with self.assertRaises(ValueError):
            rem_wire.run({"action": "list_all", "path": 3})

    # 異常系: add の at・text が無い・文字列でない時は ValueError
    def test_add_requires_at_and_text_strings(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                rem_wire.run({"action": "add", "path": _path(folder), "text": "x"})
            with self.assertRaises(ValueError):
                rem_wire.run({"action": "add", "path": _path(folder), "at": "2026-12-24T09:00:00", "text": 5})

    # 異常系: due の now が無い時は ValueError
    def test_due_requires_now(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                rem_wire.run({"action": "due", "path": _path(folder)})

    # 異常系: 時刻の形式違い・存在しない日時・空の文言は reminder の ValueError がそのまま伝わる
    def test_module_value_errors_propagate(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                rem_wire.run({"action": "add", "path": _path(folder), "at": "2026-02-30T09:00:00", "text": "x"})
            with self.assertRaises(ValueError):
                rem_wire.run({"action": "add", "path": _path(folder), "at": "2026-12-24T09:00:00", "text": " "})

    # 異常系: params が dict でない時は TypeError
    def test_non_dict_params_raise_type_error(self):
        for bad in (None, [], "x", 1):
            with self.assertRaises(TypeError):
                rem_wire.run(bad)

    # 境界: OP_NAME の値を確かめる
    def test_op_name(self):
        self.assertEqual(rem_wire.OP_NAME, "utility_reminder_op")


class TestWireIcsExportCheck(unittest.TestCase):
    # {"責務":"ics_export の wire の run と OP_NAME を確かめる","処理":["正常系は VCALENDAR の文字列の一部を確かめる","誤りは ValueError か TypeError になることを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 予定が VEVENT になり、result ではなく ics キーに文字列が入る
    def test_run_returns_vcalendar_text(self):
        out = ics_wire.run({"items": [{"at": "2026-12-24T09:00:00", "text": "資源ごみ"}], "now": "2026-12-24T08:00:00"})
        self.assertEqual(set(out.keys()), {"ics"})
        text = out["ics"]
        self.assertTrue(text.startswith("BEGIN:VCALENDAR"))
        self.assertIn("BEGIN:VEVENT", text)
        self.assertIn("DTSTART:20261224T090000", text)
        self.assertIn("SUMMARY:資源ごみ", text)
        self.assertTrue(text.endswith("END:VCALENDAR\r\n"))

    # 境界: 空の一覧は VEVENT の無い VCALENDAR になる
    def test_empty_items_gives_calendar_without_events(self):
        out = ics_wire.run({"items": [], "now": "2026-12-24T08:00:00"})
        self.assertNotIn("BEGIN:VEVENT", out["ics"])
        self.assertIn("END:VCALENDAR", out["ics"])

    # 異常系: items・now の欠落と型違いは ValueError
    def test_missing_or_wrong_typed_keys_raise_value_error(self):
        with self.assertRaises(ValueError):
            ics_wire.run({"now": "2026-12-24T08:00:00"})
        with self.assertRaises(ValueError):
            ics_wire.run({"items": [], "now": None})
        with self.assertRaises(ValueError):
            ics_wire.run({"items": {"at": "x"}, "now": "2026-12-24T08:00:00"})

    # 異常系: now の形式違い・存在しない日時は ValueError
    def test_bad_now_format_raises_value_error(self):
        with self.assertRaises(ValueError):
            ics_wire.run({"items": [], "now": "2026/12/24 08:00"})
        with self.assertRaises(ValueError):
            ics_wire.run({"items": [], "now": "2026-02-30T08:00:00"})

    # 異常系: 予定の時刻・文言が不正なら module の ValueError が伝わる
    def test_bad_item_raises_value_error(self):
        with self.assertRaises(ValueError):
            ics_wire.run({"items": [{"at": "2026-12-24", "text": "x"}], "now": "2026-12-24T08:00:00"})
        with self.assertRaises(ValueError):
            ics_wire.run({"items": [{"at": "2026-12-24T09:00:00", "text": ""}], "now": "2026-12-24T08:00:00"})

    # 異常系: params が dict でない時は TypeError
    def test_non_dict_params_raise_type_error(self):
        for bad in (None, [], "x"):
            with self.assertRaises(TypeError):
                ics_wire.run(bad)

    # 境界: OP_NAME の値を確かめる
    def test_op_name(self):
        self.assertEqual(ics_wire.OP_NAME, "utility_ics_export_op")


if __name__ == "__main__":
    unittest.main()
