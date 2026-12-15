# CSV の列の型推定と欠損の集計（U3009）の試験。各型の推定、欠損、空の列、データ行の数、拒否の入力を確かめる。
# {"責務":{"module":"profile_csv の集計結果と拒否すべき入力での例外を確かめる"},
#  "副作用":{"ファイル":"なし"},"エラー":{"なし":"試験が失敗した時のみ unittest が報告する"}}
import unittest

from csv_profile import profile_csv


# profile_csv の試験。CSV の文字列ごとに、列の型と欠損の数、拒否の例外を確かめる。
# {"責務":{"ProfileCsvTest":"profile_csv の正常系と異常系を検査する"},
#  "処理":["各テストで CSV の文字列を作り、戻り値または例外を比べる"],
#  "副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時（unittest が報告する）"}}
class ProfileCsvTest(unittest.TestCase):
    # 整数、小数、日付、文字列の四つの型が正しく推定されることを確かめる。
    # {"責務":{"test_all_types":"四つの型が正しく推定されることを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_all_types(self):
        text = "id,price,date,name\n1,1.5,2024-01-02,a\n2,3,2024-02-03,b\n"
        result = profile_csv(text)
        self.assertEqual(result["rows"], 2)
        self.assertEqual(
            [c["type"] for c in result["columns"]],
            ["integer", "decimal", "date", "text"],
        )

    # 空の値が列ごとに数えられ、型の推定は空でない値で行われることを確かめる。
    # {"責務":{"test_missing_counts":"空の値を列ごとに数え、型を空でない値から推定することを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_missing_counts(self):
        result = profile_csv("a,b\n1,\n,x\n")
        self.assertEqual(
            result["columns"],
            [
                {"name": "a", "type": "integer", "missing": 1},
                {"name": "b", "type": "text", "missing": 1},
            ],
        )

    # 全部が空の列は text として、欠損の数がデータ行の数と等しいことを確かめる。
    # {"責務":{"test_all_empty_column_is_text":"全部が空の列を text とし、欠損を行数と揃えることを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_all_empty_column_is_text(self):
        result = profile_csv("x,y\n,1\n,2\n,3\n")
        self.assertEqual(result["columns"][0], {"name": "x", "type": "text", "missing": 3})
        self.assertEqual(result["columns"][1]["type"], "integer")

    # 整数と小数が混ざる列は decimal になり、存在しない日付は text になることを確かめる。
    # {"責務":{"test_mixed_and_invalid_date":"整数と小数の混在を decimal とし、暦に無い日付を text とすることを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_mixed_and_invalid_date(self):
        result = profile_csv("n,d\n1,2024-01-01\n2.5,2024-02-30\n")
        self.assertEqual(result["columns"][0]["type"], "decimal")
        self.assertEqual(result["columns"][1]["type"], "text")

    # 改行だけの行はデータ行に数えず、引用符の中の区切りは一つの値として扱うことを確かめる。
    # {"責務":{"test_blank_lines_and_quotes":"空の行を飛ばし、引用符の中のカンマを一つの値とすることを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_blank_lines_and_quotes(self):
        result = profile_csv('名前,値\n\n"a,b",1\n\n"c",2\n')
        self.assertEqual(result["rows"], 2)
        self.assertEqual(result["columns"][0]["name"], "名前")
        self.assertEqual(result["columns"][1]["type"], "integer")

    # 見出しより列が少ない行は足りない値を空として数えることを確かめる。
    # {"責務":{"test_short_row_counts_missing":"足りない列を欠損として数えることを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_short_row_counts_missing(self):
        result = profile_csv("a,b,c\n1,2\n")
        self.assertEqual(result["columns"][2], {"name": "c", "type": "text", "missing": 1})

    # 見出しが無い入力、文字列でない入力、見出しより列が多い行が ValueError になることを確かめる。
    # {"責務":{"test_invalid_input_rejected":"見出しが無い、文字列でない、列が多い入力を ValueError で拒否することを確かめる"},"引数":{"self":"unittest のテストケース"},"戻り値":[],"副作用":{"ファイル":"なし"}}
    def test_invalid_input_rejected(self):
        for bad in ["", "\n\n", None, b"a,b\n1,2\n"]:
            with self.subTest(csv_text=bad):
                with self.assertRaises(ValueError):
                    profile_csv(bad)
        with self.assertRaises(ValueError):
            profile_csv("a,b\n1,2,3\n")
