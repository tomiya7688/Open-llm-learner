"""data_quality の試験（Issue #145）。標準ライブラリの unittest のみを使う。"""

import unittest

from data_quality import (
    contamination_ratio,
    dedupe,
    exact_duplicate_count,
    length_stats,
    ngrams,
)


# {"責務":"data_quality の純粋関数を試験する","処理":["n-gram、汚染率、重複、長さ統計の正常系と異常系を確かめる"],"引数":{},"戻り値":"なし","エラー":"試験の失敗は unittest が報告する"}
class DataQualityTest(unittest.TestCase):

    # {"責務":"ngrams が2文字の部分文字列の集合を返すことを確かめる","処理":["abcd を n=2 で切る","期待の集合と比べる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_ngrams_basic(self):
        self.assertEqual(ngrams("abcd", 2), {"ab", "bc", "cd"})

    # {"責務":"文字列が n より短い時に空集合を返すことを確かめる","処理":["ab を n=3 で切る","空集合と比べる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_ngrams_short_text_is_empty(self):
        self.assertEqual(ngrams("ab", 3), set())

    # {"責務":"文字列の長さと n が等しい時に全体が1つの n-gram になることを確かめる","処理":["abc を n=3 で切る","全体1件の集合と比べる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_ngrams_equal_length_is_whole_text(self):
        self.assertEqual(ngrams("abc", 3), {"abc"})

    # {"責務":"日本語の文字列でも文字単位で n-gram が作られることを確かめる","処理":["東京都庁 を n=2 で切る","期待の集合と比べる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_ngrams_japanese_characters(self):
        self.assertEqual(ngrams("東京都庁", 2), {"東京", "京都", "都庁"})

    # {"責務":"n=0 を ValueError で拒否することを確かめる","処理":["n=0 で ngrams を呼ぶ"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_ngrams_zero_n_rejected(self):
        with self.assertRaises(ValueError):
            ngrams("abc", 0)

    # {"責務":"bool の n を ValueError で拒否することを確かめる","処理":["n=True で ngrams を呼ぶ"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_ngrams_bool_n_rejected(self):
        with self.assertRaises(ValueError):
            ngrams("abc", True)

    # {"責務":"text が str でない時に TypeError を返すことを確かめる","処理":["整数の text で ngrams を呼ぶ"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_ngrams_non_str_text_rejected(self):
        with self.assertRaises(TypeError):
            ngrams(123, 2)

    # {"責務":"重なる文が汚染として1.0になることを確かめる","処理":["評価文の n-gram を学習文が含む例を作る","汚染率が1.0になるか確かめる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_contamination_overlapping_texts(self):
        train = ["今日は良い天気です。明日も晴れるでしょう。"]
        evals = ["今日は良い天気です"]
        self.assertEqual(contamination_ratio(train, evals, n=4), 1.0)

    # {"責務":"重ならない文が汚染として0.0になることを確かめる","処理":["共有する n-gram が無い例を作る","汚染率が0.0になるか確かめる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_contamination_disjoint_texts(self):
        self.assertEqual(contamination_ratio(["abcdefgh"], ["xyzwxyzw"], n=4), 0.0)

    # {"責務":"評価文の一部だけが重なる時に割合が0.5になることを確かめる","処理":["2件中1件が重なる例を作る","汚染率が0.5になるか確かめる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_contamination_partial_ratio(self):
        ratio = contamination_ratio(["0123456789"], ["0123456789", "ZZZZZZZZZZ"], n=5)
        self.assertEqual(ratio, 0.5)

    # {"責務":"学習データが空の時に汚染率が0.0になることを確かめる","処理":["学習 list を空にする","汚染率が0.0になるか確かめる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_contamination_empty_train(self):
        self.assertEqual(contamination_ratio([], ["abcdefgh"], n=4), 0.0)

    # {"責務":"n を省略した時に既定値8で判定することを確かめる","処理":["8文字の共通部分がある例と無い例を作る","既定の n で汚染率を求める"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_contamination_default_n_is_eight(self):
        self.assertEqual(contamination_ratio(["abcdefghijk"], ["xxabcdefghxx"]), 1.0)
        self.assertEqual(contamination_ratio(["abcdefghijk"], ["abcdefg"]), 0.0)

    # {"責務":"評価データが空の時に ValueError を返すことを確かめる","処理":["空の評価 list で汚染率を求める"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_contamination_empty_eval_rejected(self):
        with self.assertRaises(ValueError):
            contamination_ratio(["abc"], [])

    # {"責務":"train_texts が list でない時に TypeError を返すことを確かめる","処理":["文字列を学習データとして渡す"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_contamination_train_not_list_rejected(self):
        with self.assertRaises(TypeError):
            contamination_ratio("abc", ["abc"], n=2)

    # {"責務":"評価データに str でない要素がある時に TypeError を返すことを確かめる","処理":["評価 list に整数を混ぜる"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_contamination_eval_non_str_rejected(self):
        with self.assertRaises(TypeError):
            contamination_ratio(["abc"], ["abc", 1], n=2)

    # {"責務":"dedupe が最初の出現を残し順序を保つことを確かめる","処理":["a・b・a の並びを渡す","a・b だけが残るか確かめる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_dedupe_keeps_first_occurrence_in_order(self):
        self.assertEqual(dedupe(["a", "b", "a"]), ["a", "b"])

    # {"責務":"dedupe が前後の空白を除いて同一視することを確かめる","処理":["空白違いの同一文を含む list を渡す","最初の出現の文字列が残るか確かめる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_dedupe_ignores_surrounding_whitespace(self):
        self.assertEqual(dedupe([" x", "x ", "y"]), [" x", "y"])

    # {"責務":"空の list を dedupe すると空の list が返ることを確かめる","処理":["空 list を渡す"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_dedupe_empty_list(self):
        self.assertEqual(dedupe([]), [])

    # {"責務":"完全一致の重複件数を正しく数えることを確かめる","処理":["空白違いを含む list を渡す","重複件数2を期待する"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_exact_duplicate_count(self):
        self.assertEqual(exact_duplicate_count(["a", "a ", "b", "a"]), 2)

    # {"責務":"重複が無い時に件数0になることを確かめる","処理":["重複の無い list を渡す"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_exact_duplicate_count_none(self):
        self.assertEqual(exact_duplicate_count(["a", "b", "c"]), 0)

    # {"責務":"重複件数で list でない入力を TypeError にすることを確かめる","処理":["文字列を渡す"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_exact_duplicate_count_non_list_rejected(self):
        with self.assertRaises(TypeError):
            exact_duplicate_count("abc")

    # {"責務":"length_stats が最小・最大・平均を返すことを確かめる","処理":["長さ2・4・0の list を渡す","min 0・max 4・mean 2.0 を期待する"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_length_stats_basic(self):
        stats = length_stats(["ab", "abcd", ""])
        self.assertEqual(stats, {"min": 0, "max": 4, "mean": 2.0})

    # {"責務":"空の list で length_stats が ValueError を返すことを確かめる","処理":["空 list を渡す"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_length_stats_empty_rejected(self):
        with self.assertRaises(ValueError):
            length_stats([])

    # {"責務":"length_stats が要素の型を確かめることを確かめる","処理":["整数の要素を含む list を渡す"],"引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_length_stats_non_str_element_rejected(self):
        with self.assertRaises(TypeError):
            length_stats(["abc", 5])


if __name__ == "__main__":
    unittest.main()
