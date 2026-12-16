#!/usr/bin/env python3
# 申込書の空欄確認（U4215）の試験。記入順の空欄の返し方、空白の扱い、入力の拒否を確かめる。
# {"責務":{"FormCheckTest":"空欄の項目名の返し方と入力の検査を確かめる"},
#  "処理":["必須の空欄を記入順に返すことを見る","空白だけの値を空欄として扱うことを見る","不正な入力を ValueError で拒否することを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import form_check  # noqa: E402


class FormCheckTest(unittest.TestCase):
    # {"責務":{"FormCheckTest":"申込書の空欄確認の試験をまとめる"},"処理":[],"引数":[],"戻り値":[]}

    # {"責務":{"test_空欄の項目名を記入順に返す":"必須の空欄を申込書の記入順で返し、必須でない空欄は含めないことを確かめる"},
    #  "処理":["必須の順序と申込書の順序を変えて渡す","申込書の記入順で返ることを見る"],"引数":[],"戻り値":[]}
    def test_空欄の項目名を記入順に返す(self):
        form = [("氏名", "山田"), ("住所", ""), ("電話", None), ("備考", ""), ("メモ", "")]
        result = form_check.missing_fields(form, ["備考", "住所", "電話", "氏名"])
        self.assertEqual(result, ["住所", "電話", "備考"])

    # {"責務":{"test_空白だけの値を空欄として扱う":"空白だけの文字列を未記入と判定することを確かめる"},
    #  "処理":["空白のみの値を含む申込書を渡す","空欄として返ることを見る"],"引数":[],"戻り値":[]}
    def test_空白だけの値を空欄として扱う(self):
        form = [("氏名", "  "), ("住所", "東京")]
        self.assertEqual(form_check.missing_fields(form, ["氏名", "住所"]), ["氏名"])
        self.assertEqual(form_check.missing_fields(form, []), [])

    # {"責務":{"test_不正な入力を拒否する":"必須項目の欠落・項目名の重複・値の型違いを ValueError にすることを確かめる"},
    #  "処理":["各の不正な入力を渡す","ValueError が出ることを見る"],"引数":[],"戻り値":[]}
    def test_不正な入力を拒否する(self):
        with self.assertRaises(ValueError):
            form_check.missing_fields([("氏名", "山田")], ["住所"])
        with self.assertRaises(ValueError):
            form_check.missing_fields([("氏名", "山田"), ("氏名", "")], ["氏名"])
        with self.assertRaises(ValueError):
            form_check.missing_fields([("年齢", 3)], ["年齢"])
        with self.assertRaises(ValueError):
            form_check.missing_fields([("氏名", "山田")], "氏名")
        with self.assertRaises(ValueError):
            form_check.missing_fields([("氏名",)], ["氏名"])


if __name__ == "__main__":
    unittest.main()
