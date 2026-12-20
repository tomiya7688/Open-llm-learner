#!/usr/bin/env python3
# preference_check.check_pairs の試験。正常な行、欠けた項目、chosen と rejected が同じ、dict でない要素、空の rows を確かめる。標準ライブラリのみ。
# 判断: 試験は unittest のみで書き、外部への通信やファイル I/O はしない

import unittest

from preference_check import check_pairs


# {"責務":{"PreferenceCheckTest":"check_pairs の戻り値と例外を、代表的な行の形で確かめる"},
#  "処理":["正常な行で問題が出ないことを確かめる","欠けた項目・空の項目・型違いを確かめる","chosen と rejected が同じ行を確かめる","dict でない要素と空の rows を確かめる"],
#  "引数":{},
#  "戻り値":"なし（unittest の結果で合否を返す）",
#  "副作用":"なし",
#  "エラー":["rows が列でないときの TypeError を確かめる"],
#  "補足":["行番号は 0 始まり"]}
class PreferenceCheckTest(unittest.TestCase):

    # 正常な行だけなら問題の列は空であることを確かめる
    def test_valid_rows_have_no_problems(self):
        rows = [
            {"prompt": "こんにちは", "chosen": "はい、こんにちは", "rejected": "知りません"},
            {"prompt": "1+1は?", "chosen": "2です", "rejected": "3です"},
        ]
        self.assertEqual(check_pairs(rows), [])

    # 空の rows は問題が無いとみなし、空の列を返すことを確かめる
    def test_empty_rows_return_empty_list(self):
        self.assertEqual(check_pairs([]), [])

    # 項目が欠けている行を、行番号と理由付きで返すことを確かめる
    def test_missing_key_is_reported(self):
        rows = [
            {"prompt": "質問", "chosen": "良い答え"},
        ]
        problems = check_pairs(rows)
        self.assertEqual(len(problems), 1)
        self.assertEqual(problems[0]["row"], 0)
        self.assertIn("rejected", problems[0]["reason"])

    # 空文字列や空白だけの項目を欠けた項目として返すことを確かめる
    def test_blank_value_is_reported(self):
        rows = [
            {"prompt": "  ", "chosen": "答え", "rejected": "別の答え"},
        ]
        problems = check_pairs(rows)
        self.assertEqual(len(problems), 1)
        self.assertEqual(problems[0]["row"], 0)
        self.assertIn("prompt", problems[0]["reason"])

    # 文字列でない項目を問題として返すことを確かめる
    def test_non_string_value_is_reported(self):
        rows = [
            {"prompt": "質問", "chosen": 1, "rejected": "別の答え"},
        ]
        problems = check_pairs(rows)
        self.assertEqual(len(problems), 1)
        self.assertIn("chosen", problems[0]["reason"])

    # chosen と rejected が同じ行を、その行の問題として返すことを確かめる
    def test_same_chosen_and_rejected_is_reported(self):
        rows = [
            {"prompt": "質問", "chosen": "同じ答え", "rejected": "同じ答え"},
            {"prompt": "質問", "chosen": "答え", "rejected": "別の答え"},
        ]
        problems = check_pairs(rows)
        self.assertEqual(len(problems), 1)
        self.assertEqual(problems[0]["row"], 0)
        self.assertIn("同じ", problems[0]["reason"])

    # dict でない要素を、その行の問題として返し、他の行の検査は続けることを確かめる
    def test_non_dict_element_is_reported(self):
        rows = [
            "文字列の行",
            {"prompt": "質問", "chosen": "答え", "rejected": "別の答え"},
            ["リスト"],
        ]
        problems = check_pairs(rows)
        self.assertEqual([p["row"] for p in problems], [0, 2])
        for p in problems:
            self.assertIn("dict", p["reason"])

    # 1 行に複数の問題があるとき、理由をすべて返すことを確かめる
    def test_multiple_problems_in_one_row(self):
        rows = [
            {"prompt": "", "chosen": "同じ", "rejected": "同じ"},
        ]
        problems = check_pairs(rows)
        self.assertEqual(len(problems), 2)
        self.assertTrue(all(p["row"] == 0 for p in problems))

    # rows が列でないときは TypeError になることを確かめる
    def test_non_list_rows_raise_type_error(self):
        with self.assertRaises(TypeError):
            check_pairs({"prompt": "質問"})


if __name__ == "__main__":
    unittest.main()
