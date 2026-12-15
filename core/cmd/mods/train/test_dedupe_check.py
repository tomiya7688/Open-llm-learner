# 学習データの重複検出（U3006）の試験。完全一致、近い重複、重複の無い列、添字と順序、基準の範囲、入力の拒否を確かめる。
# {"責務":{"module":"find_duplicates の正常系と拒否すべき入力での例外を確かめる"},
#  "副作用":{"ファイル":"なし"},"エラー":{"なし":"試験が失敗した時のみ unittest が報告する"}}
import unittest

from dedupe_check import find_duplicates


# find_duplicates の試験。入力の列ごとに、重複の組と拒否の例外を確かめる。
# {"責務":{"FindDuplicatesTest":"find_duplicates の正常系と異常系を検査する"},
#  "処理":["各テストで入力の列を作り、戻り値または例外を比べる"],
#  "副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時（unittest が報告する）"}}
class FindDuplicatesTest(unittest.TestCase):
    # 空白だけが違う文は、完全一致として一組だけ報告されることを確かめる。
    # {"責務":{"test_exact_ignores_whitespace":"空白の違いを無視して完全一致を見つけることを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_exact_ignores_whitespace(self):
        texts = ["日本語 の文", "日本語の文", "別の文"]
        self.assertEqual(
            find_duplicates(texts),
            [{"first": 0, "second": 1, "kind": "完全"}],
        )

    # 一文字だけ付け足した長い文が、近い重複として報告されることを確かめる。
    # {"責務":{"test_near_duplicate":"三文字組の Jaccard が基準以上なら近いとして報告することを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_near_duplicate(self):
        base = "abcdefghijklmnopqrstuvwxyz0123456789"
        texts = [base, base + "!"]
        self.assertEqual(
            find_duplicates(texts, threshold=0.9),
            [{"first": 0, "second": 1, "kind": "近い"}],
        )

    # 同じ一組でも基準を上げると近いの報告が消えることを確かめる。
    # {"責務":{"test_threshold_raises_excludes_near":"基準を上げると同じ組が近いとして報告されないことを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_threshold_excludes_near(self):
        base = "abcdefghijklmnopqrstuvwxyz0123456789"
        texts = [base, base + "!"]
        self.assertEqual(find_duplicates(texts, threshold=0.99), [])

    # 完全に一致した組は「完全」だけで、「近い」には重ならないことを確かめる。
    # {"責務":{"test_exact_not_counted_as_near":"完全一致の組を近いの側に重ねないことを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_exact_not_counted_as_near(self):
        texts = ["abcdef", "abcdef"]
        self.assertEqual(
            find_duplicates(texts, threshold=0.0),
            [{"first": 0, "second": 1, "kind": "完全"}],
        )

    # 重複の無い列では空の一覧が返ることを確かめる。
    # {"責務":{"test_no_duplicates":"重複が無い時に空の一覧を返すことを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_no_duplicates(self):
        self.assertEqual(find_duplicates(["あいうえお", "かきくけこ"]), [])

    # 添字が元の列の位置で、first と second が昇順に並ぶことを確かめる。
    # {"責務":{"test_indices_refer_original_positions":"添字が元の列の位置を指し、昇順に並ぶことを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_indices_refer_original_positions(self):
        texts = ["x", "y", "x", "z", "y"]
        self.assertEqual(
            find_duplicates(texts),
            [
                {"first": 0, "second": 2, "kind": "完全"},
                {"first": 1, "second": 4, "kind": "完全"},
            ],
        )

    # 基準が範囲の外や数でない時、ValueError になることを確かめる。
    # {"責務":{"test_invalid_threshold_rejected":"範囲外や数でない基準を ValueError で拒否することを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_invalid_threshold_rejected(self):
        for bad in [-0.1, 1.1, True, "0.5", None, float("nan")]:
            with self.subTest(threshold=bad):
                with self.assertRaises(ValueError):
                    find_duplicates(["a", "b"], threshold=bad)

    # 文字列の列でない入力が ValueError になることを確かめる。
    # {"責務":{"test_invalid_texts_rejected":"文字列の列でない入力を ValueError で拒否することを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_invalid_texts_rejected(self):
        for bad in ["abc", None, [1, 2], b"ab", ["ok", None]]:
            with self.subTest(texts=bad):
                with self.assertRaises(ValueError):
                    find_duplicates(bad)
