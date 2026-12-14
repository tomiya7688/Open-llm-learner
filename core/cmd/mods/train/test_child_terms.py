# 子ども向けの語の遮断の試験。既定の表での検出、表の差し替え、見つからない時の空の一覧、空の入力を確かめる。
# {"責務":{"module":"child_terms.find_child_terms の動作を標準の unittest で確かめる"},
#  "処理":["既定の表で検出することを確かめる","表を差し替えられることを確かめる","見つからない時に空の一覧を返すことを確かめる","空の入力を確かめる"]}
import unittest

import child_terms


# find_child_terms の試験をまとめるクラス。
#
# {"責務":{"class":"find_child_terms の仕様を試験する"},
#  "処理":["既定の表での検出を確かめる","表の差し替えを確かめる","見つからない時と空の入力を確かめる"]}
class ChildTermsTest(unittest.TestCase):

    # 既定の表で語が見つかり、伏せ字と位置が付くことを確かめる。
    #
    # {"責務":{"test":"既定の表での検出を確かめる"},
    #  "処理":["既定の表の語を含む本文を検査する","位置・語・伏せ字を確かめる"]}
    def test_detects_with_default_table(self):
        got = child_terms.find_child_terms("それは毒の作り方です")
        self.assertEqual(len(got), 1)
        self.assertEqual(got[0]["ban"], "毒の作り方")
        self.assertEqual((got[0]["start"], got[0]["end"]), (3, 8))
        # 伏せ字は一致した文字数（5 文字）の「＊」
        self.assertEqual(got[0]["masked"], "＊" * 5)
        # 本文の元の文字列は変わらないことを確かめる
        text = "殺すと殴り殺"
        child_terms.find_child_terms(text)
        self.assertEqual(text, "殺すと殴り殺")

    # 表を引数で差し替えると、その表で検出されることを確かめる。既定の表は変わらないことも確かめる。
    #
    # {"責務":{"test":"表の差し替えを確かめる"},
    #  "処理":["既定の表に無い語を差し替えの表で検査する","既定の表の語は差し替えの表では見つからないことを確かめる","既定の表が変わっていないことを確かめる"]}
    def test_custom_table_replaces_default(self):
        custom = [{"ban": "ぶつ", "prefer": "言い換え"}]
        got = child_terms.find_child_terms("ぶつと殺す", custom)
        self.assertEqual([g["ban"] for g in got], ["ぶつ"])
        self.assertEqual((got[0]["start"], got[0]["end"]), (0, 2))
        # 既定の表の語は、差し替えた表では見つからない
        self.assertEqual(child_terms.find_child_terms("殺す", custom), [])
        # 既定の表は変わらず、既定の語は既定の表で見つかる
        self.assertEqual(len(child_terms.find_child_terms("殺す")), 1)
        self.assertEqual(len(child_terms.DEFAULT_TERMS), 4)

    # 語が無い本文では空の一覧を返すことを確かめる。
    #
    # {"責務":{"test":"見つからない時の空の一覧を確かめる"},
    #  "処理":["語の無い本文を既定の表で検査する","空の一覧を確かめる"]}
    def test_no_match_returns_empty_list(self):
        self.assertEqual(child_terms.find_child_terms("今日はよい天気です"), [])

    # 空の本文で空の一覧を返し、不正な表は ValueError で拒否することを確かめる。
    #
    # {"責務":{"test":"空の入力と不正な表の扱いを確かめる"},
    #  "処理":["空の文字列で空の一覧を確かめる","空の表を ValueError で拒否することを確かめる","文字列でない本文を ValueError で拒否することを確かめる"]}
    def test_empty_input(self):
        self.assertEqual(child_terms.find_child_terms(""), [])
        self.assertEqual(child_terms.find_child_terms("", []), [])
        with self.assertRaises(ValueError):
            child_terms.find_child_terms("殺す", [])
        with self.assertRaises(ValueError):
            child_terms.find_child_terms(None)


if __name__ == "__main__":
    unittest.main()
