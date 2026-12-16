# V4132 JSONL 検査の不正行（空行・閉じ忘れ・BOM 付き）の試験。外部通信はしない。
import unittest

import jsonl_check as jc


# {"責務":{"JsonlBoundaryTest":"JSONL 検査が空行を数えず、閉じ忘れと BOM 付きの行を行番号つきの問題として返すことを確かめる"}}
class JsonlBoundaryTest(unittest.TestCase):
    # {"責務":{"test_empty_lines_not_counted":"空の文字列や空白だけの行は数えず、問題にもしないことを確かめる"},
    #  "処理":["空文字、改行だけ、空白だけの行を入れた入力で ok_lines 0・問題なしを確かめる","有効な行の間に空行があっても ok_lines 2 になることを確かめる"],"引数":{},"戻り値":[]}
    def test_empty_lines_not_counted(self):
        self.assertEqual(jc.check_jsonl("", ["text"], 10), {"ok_lines": 0, "problems": []})
        self.assertEqual(jc.check_jsonl("\n\n   \n", ["text"], 10), {"ok_lines": 0, "problems": []})
        got = jc.check_jsonl('{"text":"a"}\n\n{"text":"b"}', ["text"], 10)
        self.assertEqual(got, {"ok_lines": 2, "problems": []})

    # {"責務":{"test_missing_closing_brace_reported":"閉じ忘れの行は JSON として読めないと、その行番号つきで返すことを確かめる"},
    #  "処理":["2 行目の {\"text\":\"b\" を検査し、行番号 2 の問題になることを確かめる"],"引数":{},"戻り値":[]}
    def test_missing_closing_brace_reported(self):
        got = jc.check_jsonl('{"text":"a"}\n{"text":"b"', ["text"], 10)
        self.assertEqual(got, {"ok_lines": 1, "problems": [{"line": 2, "reason": "JSON として読めない"}]})

    # {"責務":{"test_bom_line_reported":"先頭に BOM が付いた行は JSON として読めない問題になり、BOM なしの同じ行は受理されることを確かめる"},
    #  "処理":["先頭に U+FEFF を付けた 1 行の入力で問題行 1 になること、BOM なしでは ok_lines 1 になることを確かめる"],"引数":{},"戻り値":[]}
    def test_bom_line_reported(self):
        with_bom = jc.check_jsonl('﻿{"text":"a"}', ["text"], 10)
        self.assertEqual(with_bom, {"ok_lines": 0, "problems": [{"line": 1, "reason": "JSON として読めない"}]})
        without_bom = jc.check_jsonl('{"text":"a"}', ["text"], 10)
        self.assertEqual(without_bom, {"ok_lines": 1, "problems": []})

    # {"責務":{"test_line_numbers_count_blank_lines":"空行を飛ばしても行番号は物理的な行の順で数えることを確かめる"},
    #  "処理":["空行の次の 3 行目に閉じ忘れを置き、問題の行番号が 3 になることを確かめる"],"引数":{},"戻り値":[]}
    def test_line_numbers_count_blank_lines(self):
        got = jc.check_jsonl('{"text":"a"}\n\n{"text":"b"', ["text"], 10)
        self.assertEqual(got["problems"], [{"line": 3, "reason": "JSON として読めない"}])

    # {"責務":{"test_over_length_reported":"上限 10 字を超える値は、文字数超過として問題になることを確かめる"},
    #  "処理":["11 字の text を検査し、文字数が上限を超える問題になることを確かめる"],"引数":{},"戻り値":[]}
    def test_over_length_reported(self):
        got = jc.check_jsonl('{"text":"abcdefghijk"}', ["text"], 10)
        self.assertEqual(got["problems"], [{"line": 1, "reason": "文字数が上限を超える: text"}])


if __name__ == "__main__":
    unittest.main()
