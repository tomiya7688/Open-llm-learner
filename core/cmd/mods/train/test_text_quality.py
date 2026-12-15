# 学習データの行の品質（U3008）の試験。上限超過、制御文字、先頭末尾の空白、空の行の連続、拒否の入力を確かめる。
# {"責務":{"module":"check_quality の検出結果と拒否すべき入力での例外を確かめる"},
#  "副作用":{"ファイル":"なし"},"エラー":{"なし":"試験が失敗した時のみ unittest が報告する"}}
import unittest

from text_quality import check_quality


# check_quality の試験。行の列ごとに、検出された問題の一覧と拒否の例外を確かめる。
# {"責務":{"CheckQualityTest":"check_quality の正常系と異常系を検査する"},
#  "処理":["各テストで行の列を作り、戻り値または例外を比べる"],
#  "副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時（unittest が報告する）"}}
class CheckQualityTest(unittest.TestCase):
    # 上限を超える行が too_long として、行番号 1 から報告されることを確かめる。
    # {"責務":{"test_too_long":"上限を超える行を too_long として報告することを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_too_long(self):
        self.assertEqual(
            check_quality(["abc", "abcdef"], max_len=5),
            [{"line": 2, "problem": "too_long"}],
        )

    # 既定の上限（2000 文字）を超える行が検出されることを確かめる。
    # {"責務":{"test_default_max_len":"既定の上限 2000 文字を超える行を検出することを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_default_max_len(self):
        texts = ["a" * 2000, "a" * 2001]
        self.assertEqual(check_quality(texts), [{"line": 2, "problem": "too_long"}])

    # 改行とタブを除く制御文字が control_char として報告され、タブは報告されないことを確かめる。
    # {"責務":{"test_control_char":"制御文字を含む行を報告し、タブを除外することを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_control_char(self):
        self.assertEqual(
            check_quality(["a\x07", "a\tb"]),
            [{"line": 1, "problem": "control_char"}],
        )

    # 先頭か末尾に空白がある行が edge_space として報告されることを確かめる。
    # {"責務":{"test_edge_space":"先頭か末尾の空白を持つ行を edge_space として報告することを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_edge_space(self):
        self.assertEqual(
            check_quality([" a", "b ", "c"]),
            [
                {"line": 1, "problem": "edge_space"},
                {"line": 2, "problem": "edge_space"},
            ],
        )

    # 空の行が続く時、二つ目以降が repeated_blank として報告されることを確かめる。
    # {"責務":{"test_repeated_blank":"空の行の連続の二つ目以降を repeated_blank として報告することを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_repeated_blank(self):
        self.assertEqual(
            check_quality(["a", "", "", "", "b"]),
            [
                {"line": 3, "problem": "repeated_blank"},
                {"line": 4, "problem": "repeated_blank"},
            ],
        )

    # 問題の無い列では空の一覧が返ることを確かめる。
    # {"責務":{"test_no_problem":"問題の無い列で空の一覧を返すことを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_no_problem(self):
        self.assertEqual(check_quality(["abc", "def"]), [])

    # 一行に複数の問題があれば、問題ごとに別の項目として報告されることを確かめる。
    # {"責務":{"test_multiple_problems_on_one_line":"一行の複数の問題を別々の項目にすることを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_multiple_problems_on_one_line(self):
        self.assertEqual(
            check_quality([" a\x07 "], max_len=2),
            [
                {"line": 1, "problem": "too_long"},
                {"line": 1, "problem": "control_char"},
                {"line": 1, "problem": "edge_space"},
            ],
        )

    # 上限が範囲外や整数でない時、また入力が文字列の列でない時に ValueError になることを確かめる。
    # {"責務":{"test_invalid_arguments_rejected":"不正な上限と入力を ValueError で拒否することを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_invalid_arguments_rejected(self):
        for bad in [0, -1, True, 1.5, "5", None]:
            with self.subTest(max_len=bad):
                with self.assertRaises(ValueError):
                    check_quality(["a"], max_len=bad)
        for bad in ["abc", None, [1], b"ab"]:
            with self.subTest(texts=bad):
                with self.assertRaises(ValueError):
                    check_quality(bad)
