# 文字数の制限の確認（U2317）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"一行の上限・総行数の上限・文字数の計数・不正な引数の拒否を確かめる"},
#  "処理":["上限ちょうどは超過にしないことを確かめる","超過した行と超過分を確かめる","総行数の超過を確かめる","空行を一行として数えることを確かめる","結合文字を一字として数えることを確かめる","全角と半角を一字として数えることを確かめる","count_chars が改行を除いて数えることを確かめる","不正な引数が ValueError になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest

import line_limit_tools as ll


# {"責務":{"LineLimitToolsTest":"line_limit_tools の確認結果と計数、不正な引数の拒否を確かめる unittest の試験群"}}
class LineLimitToolsTest(unittest.TestCase):

    # {"責務":{"test_exact_limit_is_ok":"一行が上限ちょうどの時は超過にならないことを確かめる"}}
    def test_exact_limit_is_ok(self):
        r = ll.check_lines(["あいうえお", "abcde"], max_chars=5, max_lines=2)
        self.assertTrue(r["ok"])
        self.assertEqual(r["too_long"], [])
        self.assertFalse(r["too_many_lines"])

    # {"責務":{"test_over_limit_reports_line_and_excess":"上限を超えた行の行番号・文字数・超過分が返ることを確かめる"}}
    def test_over_limit_reports_line_and_excess(self):
        r = ll.check_lines(["短い", "abcdefg", "ok"], max_chars=5, max_lines=10)
        self.assertFalse(r["ok"])
        self.assertEqual(r["too_long"], [{"line_no": 2, "chars": 7, "over_by": 2}])
        self.assertIn("2行目", r["display"])

    # {"責務":{"test_too_many_lines":"総行数が上限を超えた時に too_many_lines が真になることを確かめる"}}
    def test_too_many_lines(self):
        r = ll.check_lines(["a", "b", "c"], max_chars=10, max_lines=2)
        self.assertFalse(r["ok"])
        self.assertTrue(r["too_many_lines"])
        self.assertEqual(r["too_long"], [])
        self.assertIn("行数", r["display"])

    # {"責務":{"test_empty_line_counts_as_line":"空行が一行として数えられ、文字数は 0 になることを確かめる"}}
    def test_empty_line_counts_as_line(self):
        r = ll.check_lines(["", "", ""], max_chars=1, max_lines=2)
        self.assertFalse(r["ok"])
        self.assertTrue(r["too_many_lines"])
        self.assertEqual(r["too_long"], [])

    # {"責務":{"test_empty_list_is_ok":"行が一つも無い場合は上限内として扱うことを確かめる"}}
    def test_empty_list_is_ok(self):
        r = ll.check_lines([], max_chars=1, max_lines=1)
        self.assertTrue(r["ok"])

    # {"責務":{"test_combining_marks_count_as_one":"結合文字が NFC で一字になり、上限の判定に効くことを確かめる"}}
    def test_combining_marks_count_as_one(self):
        # 「が」は「か」と結合用の濁点の二字で書いても、NFC では一字になる
        decomposed = "が"
        self.assertEqual(len(decomposed), 2)
        r = ll.check_lines([decomposed * 3], max_chars=3, max_lines=1)
        self.assertTrue(r["ok"])
        self.assertEqual(ll.count_chars(decomposed), 1)

    # {"責務":{"test_fullwidth_and_halfwidth_count_as_one":"全角と半角をどちらも一字として数えることを確かめる"}}
    def test_fullwidth_and_halfwidth_count_as_one(self):
        r = ll.check_lines(["ＡＢＣabc漢字"], max_chars=8, max_lines=1)
        self.assertTrue(r["ok"])
        self.assertEqual(ll.count_chars("ＡＢＣabc漢字"), 8)

    # {"責務":{"test_count_chars_ignores_newlines_but_counts_spaces":"改行を除き、空白は数えることを確かめる"}}
    def test_count_chars_ignores_newlines_but_counts_spaces(self):
        self.assertEqual(ll.count_chars("ab c\n\r\nd"), 5)
        self.assertEqual(ll.count_chars(""), 0)
        self.assertEqual(ll.count_chars("   "), 3)

    # {"責務":{"test_invalid_limits_raise":"上限が 1 未満・整数でない・bool の場合に ValueError になることを確かめる"}}
    def test_invalid_limits_raise(self):
        for bad in [0, -1, 1.5, "3", True, None]:
            with self.assertRaises(ValueError):
                ll.check_lines(["a"], max_chars=bad, max_lines=1)
            with self.assertRaises(ValueError):
                ll.check_lines(["a"], max_chars=1, max_lines=bad)

    # {"責務":{"test_invalid_lines_raise":"lines が文字列・非文字列の要素・改行を含む要素の場合に ValueError になることを確かめる"}}
    def test_invalid_lines_raise(self):
        with self.assertRaises(ValueError):
            ll.check_lines("abc", max_chars=5, max_lines=1)
        with self.assertRaises(ValueError):
            ll.check_lines(["a", 1], max_chars=5, max_lines=2)
        with self.assertRaises(ValueError):
            ll.check_lines(["a\nb"], max_chars=5, max_lines=2)
        with self.assertRaises(ValueError):
            ll.count_chars(123)


if __name__ == "__main__":
    unittest.main()
