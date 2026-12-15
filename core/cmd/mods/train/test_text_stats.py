# 学習データの文字の統計（U3007）の試験。文の数、字数、平均の丸め、空の文、制御文字、拒否の入力を確かめる。
# {"責務":{"module":"text_stats の集計結果と拒否すべき入力での例外を確かめる"},
#  "副作用":{"ファイル":"なし"},"エラー":{"なし":"試験が失敗した時のみ unittest が報告する"}}
import unittest

from text_stats import text_stats


# text_stats の試験。入力の列ごとに、集計の値と拒否の例外を確かめる。
# {"責務":{"TextStatsTest":"text_stats の正常系と異常系を検査する"},
#  "処理":["各テストで入力の列を作り、戻り値または例外を比べる"],
#  "副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時（unittest が報告する）"}}
class TextStatsTest(unittest.TestCase):
    # 基本の集計（文の数、総字数、平均、最長）が正しいことを確かめる。
    # {"責務":{"test_basic_counts":"文の数、総字数、平均、最長が正しく求まることを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_basic_counts(self):
        self.assertEqual(
            text_stats(["abc", "de"]),
            {
                "sentences": 2,
                "total_chars": 5,
                "avg_chars": 2.5,
                "max_chars": 3,
                "blank_sentences": 0,
                "control_sentences": 0,
            },
        )

    # 空の列では全部が 0 になることを確かめる。
    # {"責務":{"test_empty_list":"空の列で全ての値が 0 になることを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_empty_list(self):
        self.assertEqual(
            text_stats([]),
            {
                "sentences": 0,
                "total_chars": 0,
                "avg_chars": 0.0,
                "max_chars": 0,
                "blank_sentences": 0,
                "control_sentences": 0,
            },
        )

    # 空の文と空白だけの文が blank_sentences に数えられることを確かめる。
    # {"責務":{"test_blank_sentences":"空白だけの文と空の文を数えることを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_blank_sentences(self):
        result = text_stats(["  ", "", "　\t", "x"])
        self.assertEqual(result["blank_sentences"], 3)
        self.assertEqual(result["sentences"], 4)

    # 改行とタブは制御文字に数えず、それ以外の制御文字だけを数えることを確かめる。
    # {"責務":{"test_control_excludes_newline_and_tab":"改行とタブを除いた制御文字だけを数えることを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_control_excludes_newline_and_tab(self):
        result = text_stats(["a\x01b", "a\tb\nc", "ok", "bell\x07"])
        self.assertEqual(result["control_sentences"], 2)

    # 平均が小数第一位に丸められることを確かめる。
    # {"責務":{"test_average_rounded_to_one_decimal":"平均が小数第一位に丸められることを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_average_rounded_to_one_decimal(self):
        # 合計 5 を 3 文で割ると 1.666... なので 1.7 になる
        self.assertEqual(text_stats(["a", "bb", "cc"])["avg_chars"], 1.7)

    # 日本語の字数が文字数（str の長さ）で数えられることを確かめる。
    # {"責務":{"test_japanese_length":"日本語の字数を文字数で数えることを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_japanese_length(self):
        result = text_stats(["日本語です"])
        self.assertEqual(result["total_chars"], 5)
        self.assertEqual(result["max_chars"], 5)

    # 文字列の列でない入力が ValueError になることを確かめる。
    # {"責務":{"test_invalid_input_rejected":"文字列の列でない入力を ValueError で拒否することを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_invalid_input_rejected(self):
        for bad in ["abc", None, ["ok", 1], b"ab"]:
            with self.subTest(texts=bad):
                with self.assertRaises(ValueError):
                    text_stats(bad)
