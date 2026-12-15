#!/usr/bin/env python3
# 翻訳データの検査と結合（U3904）の試験。行の検査・問題の行番号・重複の除去と順序を確かめる。
# {"責務":{"TranslationJsonlTest":"翻訳の JSONL の検査と組の結合が条件どおりか確かめる"},
#  "処理":["正しい行と問題のある行を分けて数える","行番号と理由を確かめる","結合で重複が除かれ先頭の順が残ることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import translation_jsonl  # noqa: E402


class TranslationJsonlTest(unittest.TestCase):
    # {"責務":{"TranslationJsonlTest":"翻訳の JSONL の検査と結合の条件を確かめる"},
    #  "処理":["行の検査の結果を比べる","結合の重複除去と順序を確かめる","不正な引数で ValueError を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}

    def test_check_counts_valid_lines(self):
        # src と dst が非空の行を正しい行として数える
        lines = ['{"src": "hello", "dst": "こんにちは"}', '{"src": "a", "dst": "b"}']
        self.assertEqual(translation_jsonl.check_pairs(lines), {"ok": 2, "errors": []})

    def test_check_reports_line_numbers_and_reasons(self):
        # 行番号は1始まりで、問題のある行ごとに理由を返す
        lines = [
            '{"src": "a", "dst": "b"}',
            "not json",
            '{"src": "", "dst": "b"}',
            '{"src": "a"}',
            "[1, 2]",
            "",
        ]
        result = translation_jsonl.check_pairs(lines)
        self.assertEqual(result["ok"], 1)
        self.assertEqual([e["line"] for e in result["errors"]], [2, 3, 4, 5, 6])
        self.assertIn("JSON", result["errors"][0]["reason"])
        self.assertIn("src", result["errors"][1]["reason"])
        self.assertIn("dst", result["errors"][2]["reason"])

    def test_check_rejects_non_string_and_non_list(self):
        # 行が str でない、または入力が list でなければ ValueError にする
        with self.assertRaises(ValueError):
            translation_jsonl.check_pairs([{"src": "a", "dst": "b"}])
        with self.assertRaises(ValueError):
            translation_jsonl.check_pairs("abc")

    def test_merge_concatenates_and_removes_exact_duplicates(self):
        # 結合は a の後に b を並べ、(src, dst) が同じ組は最初の一つだけ残す
        a = [{"src": "x", "dst": "1"}, {"src": "y", "dst": "2"}]
        b = [{"src": "y", "dst": "2"}, {"src": "y", "dst": "3"}, {"src": "x", "dst": "1"}]
        self.assertEqual(
            translation_jsonl.merge_pairs(a, b),
            [{"src": "x", "dst": "1"}, {"src": "y", "dst": "2"}, {"src": "y", "dst": "3"}],
        )

    def test_merge_empty_and_rejects_bad_input(self):
        # 空の列同士の結合は空、組に src や dst がなければ ValueError にする
        self.assertEqual(translation_jsonl.merge_pairs([], []), [])
        with self.assertRaises(ValueError):
            translation_jsonl.merge_pairs([{"src": "a"}], [])
        with self.assertRaises(ValueError):
            translation_jsonl.merge_pairs(None, [])


if __name__ == "__main__":
    unittest.main()
