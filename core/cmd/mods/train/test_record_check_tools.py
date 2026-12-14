# 記録の定型項目の検査（U2310）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"必須項目の欠け・未知の項目・日付の重複の結果と、不正な入力の拒否を確かめる"},
#  "処理":["欠けた必須項目を確かめる","未知の項目を確かめる","空白だけの値を欠けとして確かめる","日付の重複を確かめる","空の required と辞書でない record が ValueError になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest

import record_check_tools as rc


# {"責務":{"RecordCheckToolsTest":"record_check_tools の検査結果と拒否の動作を確かめる unittest の試験群"}}
class RecordCheckToolsTest(unittest.TestCase):

    # {"責務":{"test_ok_when_all_required_present":"必須項目が揃い未知の項目が無ければ問題なしになることを確かめる"}}
    def test_ok_when_all_required_present(self):
        r = rc.check_record({"日付": "2026-01-01", "金額": 100}, ["日付", "金額"])
        self.assertTrue(r["ok"])
        self.assertEqual((r["missing"], r["unknown"]), ([], []))

    # {"責務":{"test_missing_required":"無い必須項目が missing に要求の順序で入ることを確かめる"}}
    def test_missing_required(self):
        r = rc.check_record({"金額": 100}, ["日付", "金額", "担当"])
        self.assertFalse(r["ok"])
        self.assertEqual(r["missing"], ["日付", "担当"])
        self.assertIn("日付", r["display"])

    # {"責務":{"test_unknown_item":"必須項目に無い項目が unknown に入り、ok が偽になることを確かめる"}}
    def test_unknown_item(self):
        r = rc.check_record({"日付": "2026-01-01", "備考": "x"}, ["日付"])
        self.assertFalse(r["ok"])
        self.assertEqual(r["unknown"], ["備考"])
        self.assertEqual(r["missing"], [])

    # {"責務":{"test_none_and_empty_are_missing":"None と空文字が欠けとして扱われることを確かめる"}}
    def test_none_and_empty_are_missing(self):
        r = rc.check_record({"日付": None, "金額": ""}, ["日付", "金額"])
        self.assertEqual(r["missing"], ["日付", "金額"])

    # {"責務":{"test_whitespace_only_is_missing":"空白だけ・全角空白だけの値が欠けとして扱われることを確かめる"}}
    def test_whitespace_only_is_missing(self):
        r = rc.check_record({"日付": "  \t ", "担当": "　"}, ["日付", "担当"])
        self.assertEqual(r["missing"], ["日付", "担当"])
        self.assertFalse(r["ok"])

    # {"責務":{"test_zero_and_false_are_not_empty":"0 や False は値があるので欠けとしないことを確かめる"}}
    def test_zero_and_false_are_not_empty(self):
        r = rc.check_record({"金額": 0, "済": False}, ["金額", "済"])
        self.assertTrue(r["ok"])

    # {"責務":{"test_display_is_one_line":"表示文が改行を含まない一行の日本語になることを確かめる"}}
    def test_display_is_one_line(self):
        r = rc.check_record({"備考": "x"}, ["日付"])
        self.assertNotIn("\n", r["display"])
        self.assertIn("未知の項目", r["display"])

    # {"責務":{"test_duplicates_by_date":"同じ日付の記録が二つ以上あると duplicates に位置付きで入ることを確かめる"}}
    def test_duplicates_by_date(self):
        records = [
            {"日付": "2026-01-01", "金額": 1},
            {"日付": "2026-01-02", "金額": 2},
            {"日付": " 2026-01-01 ", "金額": 3},
        ]
        r = rc.check_records(records, ["日付", "金額"])
        self.assertFalse(r["ok"])
        self.assertEqual(r["duplicates"], [{"date": "2026-01-01", "indices": [0, 2]}])

    # {"責務":{"test_custom_date_key":"日付の項目名を引数で変えられることを確かめる"}}
    def test_custom_date_key(self):
        records = [{"day": "d1", "金額": 1}, {"day": "d1", "金額": 2}]
        r = rc.check_records(records, ["day", "金額"], date_key="day")
        self.assertEqual(len(r["duplicates"]), 1)
        self.assertFalse(r["ok"])

    # {"責務":{"test_no_duplicates_when_dates_differ_in_type":"1 と \"1\" は別の日付として重複にしないことを確かめる"}}
    def test_no_duplicates_when_dates_differ_in_type(self):
        r = rc.check_records([{"日付": 1, "金額": 1}, {"日付": "1", "金額": 2}], ["日付", "金額"])
        self.assertEqual(r["duplicates"], [])
        self.assertTrue(r["ok"])

    # {"責務":{"test_empty_date_not_counted_as_duplicate":"空の日付は重複の判定から外れ、欠けとして results に出ることを確かめる"}}
    def test_empty_date_not_counted_as_duplicate(self):
        records = [{"日付": "", "金額": 1}, {"日付": "", "金額": 2}]
        r = rc.check_records(records, ["日付", "金額"])
        self.assertEqual(r["duplicates"], [])
        self.assertEqual(r["results"][0]["missing"], ["日付"])
        self.assertFalse(r["ok"])

    # {"責務":{"test_empty_required_raises":"required が空の一覧のとき ValueError になることを確かめる"}}
    def test_empty_required_raises(self):
        with self.assertRaises(ValueError):
            rc.check_record({"日付": "x"}, [])
        with self.assertRaises(ValueError):
            rc.check_records([{"日付": "x"}], [])

    # {"責務":{"test_non_dict_record_raises":"record が辞書でないとき ValueError になることを確かめる"}}
    def test_non_dict_record_raises(self):
        with self.assertRaises(ValueError):
            rc.check_record(["日付", "x"], ["日付"])
        with self.assertRaises(ValueError):
            rc.check_records([{"日付": "x"}, "not a dict"], ["日付"])

    # {"責務":{"test_required_string_and_bad_names_raise":"required が文字列や空の項目名のとき ValueError になることを確かめる"}}
    def test_required_string_and_bad_names_raise(self):
        with self.assertRaises(ValueError):
            rc.check_record({"日付": "x"}, "日付")
        with self.assertRaises(ValueError):
            rc.check_record({"日付": "x"}, ["日付", " "])

    # {"責務":{"test_required_duplicates_are_merged":"required に同じ項目名が重なっても一度だけ検査されることを確かめる"}}
    def test_required_duplicates_are_merged(self):
        r = rc.check_record({"日付": ""}, ["日付", "日付"])
        self.assertEqual(r["missing"], ["日付"])


if __name__ == "__main__":
    unittest.main()
