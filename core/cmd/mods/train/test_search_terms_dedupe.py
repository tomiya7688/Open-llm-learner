# 検索語の重複除去（search_terms_dedupe.dedupe_search_terms）の試験。標準ライブラリの unittest だけを使う。
# 正規化後の重複、初出順、空の語、空の入力、不正な型を確かめる。
# {"責務":{"test_search_terms_dedupe":"dedupe_search_terms を、重複・順序・空の語・空の入力・不正な型の各場合で試験する"},
#  "処理":["正規化後に同じになる語の重複を除くことを確かめる","初出の順序が保たれることを確かめる","空になる語が除かれることを確かめる","不正な型で TypeError になることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（一時フォルダも使わない）"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import search_terms_dedupe  # noqa: E402


# SearchTermsDedupeTest
# {"責務":"検索語の重複除去の結果と不正入力を検査する","処理":"各テストが入力を組み、戻り値または例外を確かめる","副作用":"なし","補足":"実行は cd core/cmd/mods/train && python3 -m unittest test_search_terms_dedupe -q。"}
class SearchTermsDedupeTest(unittest.TestCase):

    # 大文字小文字・全角半角の違いだけの語が、正規化後に同じとして 1 つになることを確かめる。
    def test_duplicates_after_normalization_removed(self):
        self.assertEqual(
            search_terms_dedupe.dedupe_search_terms(["Python", "python", "ＰＹＴＨＯＮ"]),
            ["python"],
        )

    # 初めて現れた順序が保たれ、後から出た重複は捨てられることを確かめる。
    def test_first_occurrence_order_kept(self):
        self.assertEqual(
            search_terms_dedupe.dedupe_search_terms(["猫", "犬", "猫", "鳥", "犬"]),
            ["猫", "犬", "鳥"],
        )

    # 空白だけの語や空文字は結果から除かれることを確かめる。
    def test_empty_terms_removed(self):
        self.assertEqual(
            search_terms_dedupe.dedupe_search_terms(["", "   ", "　", "猫"]),
            ["猫"],
        )

    # 前後の空白が取れた語が結果に入り、空白違いの重複も 1 つになることを確かめる。
    def test_whitespace_normalized_before_dedupe(self):
        self.assertEqual(
            search_terms_dedupe.dedupe_search_terms(["  猫  ", "猫", "猫\t"]),
            ["猫"],
        )

    # 空の入力は空の list を返すことを確かめる。
    def test_empty_input(self):
        self.assertEqual(search_terms_dedupe.dedupe_search_terms([]), [])

    # tuple も受け付け、結果は list になることを確かめる。
    def test_tuple_input_returns_list(self):
        self.assertEqual(
            search_terms_dedupe.dedupe_search_terms(("a", "A", "b")),
            ["a", "b"],
        )

    # 入力の list が書き換えられないことを確かめる。
    def test_input_not_mutated(self):
        terms = ["猫", "猫"]
        search_terms_dedupe.dedupe_search_terms(terms)
        self.assertEqual(terms, ["猫", "猫"])

    # list・tuple 以外の入力は TypeError になることを確かめる。
    def test_non_sequence_raises_type_error(self):
        for bad in ["猫", None, 1, {"猫"}, "猫".encode("utf-8")]:
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    search_terms_dedupe.dedupe_search_terms(bad)

    # 要素に str 以外が混ざると TypeError になることを確かめる（ValueError にはしない）。
    def test_non_str_element_raises_type_error(self):
        for bad in [[None], [1], ["猫", "犬".encode("utf-8")], [True], [["猫"]]]:
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    search_terms_dedupe.dedupe_search_terms(bad)


if __name__ == "__main__":
    unittest.main()
