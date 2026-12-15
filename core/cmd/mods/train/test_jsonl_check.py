#!/usr/bin/env python3
# 学習データの JSONL 検査（jsonl_check）の試験（U3202）。行番号・空行・必須キー・文字数・拒否を確かめる。
# {"責務":{"JsonlCheckTest":"JSONL 検査が行番号、空行、必須キー、文字数、不正な引数の扱いを守ることを確かめる"},
#  "処理":["正しい行と問題のある行が混ざった例を比べる","空行と CRLF の扱いを見る","不正な引数が ValueError になることを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jsonl_check  # noqa: E402


class JsonlCheckTest(unittest.TestCase):
    # {"責務":{"JsonlCheckTest":"JSONL 検査の既知の例と拒否の条件を確かめる"},
    #  "処理":["既知の例の戻り値を比べる","不正な引数を渡して ValueError を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}

    def test_empty_text_has_no_lines_and_no_problems(self):
        # 空の文字列は数える行が無いので、正しい行数 0 と問題なし
        self.assertEqual(jsonl_check.check_jsonl("", ["q"], 10), {"ok_lines": 0, "problems": []})

    def test_blank_lines_are_not_counted(self):
        # 空行と空白だけの行は数えず、行番号は物理的な行の位置を使う
        text = '{"q":"a"}\n\n   \n{"q":"b"}\n'
        result = jsonl_check.check_jsonl(text, ["q"], 10)
        self.assertEqual(result, {"ok_lines": 2, "problems": []})

    def test_missing_key_is_reported_with_line_number(self):
        # 必須キーが無い行は、行番号（1始まり）つきで問題になる
        text = '{"q":"a","a":"b"}\n\n{"q":"c"}\n'
        result = jsonl_check.check_jsonl(text, ["q", "a"], 10)
        self.assertEqual(result["ok_lines"], 1)
        self.assertEqual(result["problems"], [{"line": 3, "reason": "必須キーがない: a"}])

    def test_parse_error_and_non_object_are_problems(self):
        # 読めない行と、オブジェクトでない行は問題になる
        text = '{"q":"a"}\n{"q":\n[1, 2]\n"text"\n'
        result = jsonl_check.check_jsonl(text, ["q"], 10)
        self.assertEqual(result["ok_lines"], 1)
        self.assertEqual(
            result["problems"],
            [
                {"line": 2, "reason": "JSON として読めない"},
                {"line": 3, "reason": "JSON オブジェクトでない"},
                {"line": 4, "reason": "JSON オブジェクトでない"},
            ],
        )

    def test_non_string_value_is_a_problem(self):
        # 必須キーの値が文字列でなければ問題になる（数や null も含む）
        text = '{"q":1}\n{"q":null}\n{"q":"ok"}\n'
        result = jsonl_check.check_jsonl(text, ["q"], 10)
        self.assertEqual(result["ok_lines"], 1)
        self.assertEqual(
            result["problems"],
            [
                {"line": 1, "reason": "値が文字列でない: q"},
                {"line": 2, "reason": "値が文字列でない: q"},
            ],
        )

    def test_length_limit_counts_characters(self):
        # 文字数は文字（コードポイント）で数え、上限を超えた行は問題になる
        text = '{"q":"あいう"}\n'
        self.assertEqual(jsonl_check.check_jsonl(text, ["q"], 3)["ok_lines"], 1)
        result = jsonl_check.check_jsonl(text, ["q"], 2)
        self.assertEqual(result["problems"], [{"line": 1, "reason": "文字数が上限を超える: q"}])

    def test_crlf_lines_are_accepted(self):
        # 行末が CRLF でも正しく読める
        result = jsonl_check.check_jsonl('{"q":"a"}\r\n{"q":"b"}\r\n', ["q"], 10)
        self.assertEqual(result, {"ok_lines": 2, "problems": []})

    def test_empty_required_keys_only_checks_objects(self):
        # 必須キーが空の列なら、オブジェクトであることだけを確かめる
        result = jsonl_check.check_jsonl('{}\n{"any":1}\n[]\n', [], 1)
        self.assertEqual(result["ok_lines"], 2)
        self.assertEqual(result["problems"], [{"line": 3, "reason": "JSON オブジェクトでない"}])

    def test_one_problem_per_line(self):
        # 1行に複数の問題があっても、最初の1件だけを返す。正しい行数と問題の行数の合計は空行を除いた行数
        text = '{"a":1,"b":2}\n{"q":"ok","b":"x"}\n'
        result = jsonl_check.check_jsonl(text, ["q", "b"], 10)
        self.assertEqual(result["problems"], [{"line": 1, "reason": "必須キーがない: q"}])
        self.assertEqual(result["ok_lines"], 1)
        self.assertEqual(result["ok_lines"] + len(result["problems"]), 2)

    def test_rejects_non_string_text(self):
        # text が str でなければ ValueError
        for text in (None, b"{}", ["{}"]):
            with self.assertRaises(ValueError):
                jsonl_check.check_jsonl(text, ["q"], 10)

    def test_rejects_bad_required_keys(self):
        # required_keys は文字列の列でなければならない（単独の文字列も不可）
        for keys in ("q", None, [1], ["q", None], {"q": 1}):
            with self.assertRaises(ValueError):
                jsonl_check.check_jsonl("{}", keys, 10)

    def test_rejects_bad_max_chars(self):
        # max_chars は bool を除く 1 以上の int
        for max_chars in (0, -1, True, False, 1.0, "10", None):
            with self.assertRaises(ValueError):
                jsonl_check.check_jsonl("{}", ["q"], max_chars)


    def test_only_blank_lines(self):
        # 空行と空白だけの行だけの入力は、正しい行も問題も 0 になることを確かめる
        self.assertEqual(jsonl_check.check_jsonl("\n\n   \n", ["q"], 5), {"ok_lines": 0, "problems": []})

    def test_empty_required_keys_ignores_length(self):
        # 必須キーが空なら、値の文字数の上限も確かめないことを確かめる
        result = jsonl_check.check_jsonl('{"q":"toolong"}\n', [], 1)
        self.assertEqual(result, {"ok_lines": 1, "problems": []})

    def test_bool_value_and_non_json_lines(self):
        # 真偽値の値は文字列でないとして問題になり、JSON でない行も別の理由で報告されることを確かめる
        text = '{"q":true}\n[]\nnot json\n'
        result = jsonl_check.check_jsonl(text, ["q"], 5)
        self.assertEqual(result["ok_lines"], 0)
        self.assertEqual(
            result["problems"],
            [
                {"line": 1, "reason": "値が文字列でない: q"},
                {"line": 2, "reason": "JSON オブジェクトでない"},
                {"line": 3, "reason": "JSON として読めない"},
            ],
        )

    def test_deep_nesting_is_unreadable(self):
        # 極端に深い入れ子は RecursionError ではなく「JSON として読めない」として報告されることを確かめる
        result = jsonl_check.check_jsonl("[" * 100000, ["q"], 5)
        self.assertEqual(result, {"ok_lines": 0, "problems": [{"line": 1, "reason": "JSON として読めない"}]})


if __name__ == "__main__":
    unittest.main()
