# Markdown パイプ表の列数検査（neo 関数と wire 層）の試験。
# {"責務":"neo_md_table_column_match_check と wire_md_table_column_match_check の振る舞いを確かめる","処理":["neo 関数の正常系と異常系を試験する","wire 層の run の省略、型違い、欠落、変更の有無を試験する"],"引数":{"なし":"unittest から実行する"},"戻り値":{"型":"なし","内容":"試験の結果は unittest の報告として出る"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"試験が失敗すると unittest が報告する"}}
import unittest

from neo_md_table_column_match_check import neo_md_table_column_match_check
from wire_md_table_column_match_check import OP_NAME, run


# {"責務":"neo 関数の列数検査を試験する","処理":["正しい表が ok になることを確かめる","列数違い、区切り行の欠落、見出しだけ、空の一覧、型違い、空白とパイプの扱いを確かめる"],"引数":{"なし":"unittest.TestCase を継承する"},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"各メソッドが失敗を報告する"}}
class TestNeoMdTableColumnMatchCheck(unittest.TestCase):
    # {"責務":"正しい表（見出し、区切り行、同じ列数の行）が ok になることを確かめる","処理":["3行の表を渡す","ok が True、columns が 2、problems が空であることを確かめる"],"引数":{"なし":"試験メソッド"},"戻り値":{"型":"なし","内容":"試験の合否"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"合わなければ失敗"}}
    def test_matching_table_is_ok(self) -> None:
        # 見出し2列、区切り行2列、データ行2列の正しい表
        lines = ["| a | b |", "|---|---|", "| 1 | 2 |"]
        result = neo_md_table_column_match_check(lines)
        self.assertTrue(result["ok"])
        self.assertEqual(result["columns"], 2)
        self.assertEqual(result["problems"], [])

    # {"責務":"列数が違う行が行番号つきで問題になることを確かめる","処理":["3行目だけ1列の表を渡す","ok が False、problems に3行目が含まれることを確かめる"],"引数":{"なし":"試験メソッド"},"戻り値":{"型":"なし","内容":"試験の合否"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"合わなければ失敗"}}
    def test_mismatched_row_reports_line_number(self) -> None:
        # 3行目だけ列が1つ足りない
        lines = ["| a | b |", "|---|---|", "| 1 |"]
        result = neo_md_table_column_match_check(lines)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("3行目", result["problems"][0])

    # {"責務":"区切り行が無い時に問題になることを確かめる","処理":["2行目が区切りでない表を渡す","ok が False、problems に区切り行の説明が有ることを確かめる"],"引数":{"なし":"試験メソッド"},"戻り値":{"型":"なし","内容":"試験の合否"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"合わなければ失敗"}}
    def test_missing_separator_is_reported(self) -> None:
        # 2行目がデータ行なので、区切り行として扱われない
        lines = ["| a | b |", "| 1 | 2 |"]
        result = neo_md_table_column_match_check(lines)
        self.assertFalse(result["ok"])
        self.assertTrue(any("区切り行" in p for p in result["problems"]))

    # {"責務":"見出しだけの表が区切り行の欠落として問題になることを確かめる","処理":["1行だけの表を渡す","ok が False、columns が 2、区切り行の欠落が問題に入ることを確かめる"],"引数":{"なし":"試験メソッド"},"戻り値":{"型":"なし","内容":"試験の合否"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"合わなければ失敗"}}
    def test_single_header_only_is_reported(self) -> None:
        # 見出しだけで、区切り行が無い
        result = neo_md_table_column_match_check(["| a | b |"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["columns"], 2)
        self.assertTrue(any("区切り行" in p for p in result["problems"]))

    # {"責務":"空の一覧が ok で columns が None になることを確かめる","処理":["空の一覧を渡す","ok が True、columns が None、problems が空であることを確かめる"],"引数":{"なし":"試験メソッド"},"戻り値":{"型":"なし","内容":"試験の合否"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"合わなければ失敗"}}
    def test_empty_list_is_ok_with_none_columns(self) -> None:
        result = neo_md_table_column_match_check([])
        self.assertEqual(result, {"ok": True, "columns": None, "problems": []})

    # {"責務":"要素に str 以外が有る時に ValueError になることを確かめる","処理":["2行目に数値を入れた一覧を渡す","ValueError が出ることを確かめる"],"引数":{"なし":"試験メソッド"},"戻り値":{"型":"なし","内容":"試験の合否"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"例外が出なければ失敗"}}
    def test_non_str_element_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            neo_md_table_column_match_check(["| a |", 3])

    # {"責務":"lines が list でない時に TypeError になることを確かめる","処理":["文字列を渡す","TypeError が出ることを確かめる"],"引数":{"なし":"試験メソッド"},"戻り値":{"型":"なし","内容":"試験の合否"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"例外が出なければ失敗"}}
    def test_non_list_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            neo_md_table_column_match_check("| a |")

    # {"責務":"セルの前後の空白とパイプの周りの空白を除いて数えることを確かめる","処理":["空白の多い見出しと区切り行とデータ行を渡す","ok が True、columns が 2 であることを確かめる"],"引数":{"なし":"試験メソッド"},"戻り値":{"型":"なし","内容":"試験の合否"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"合わなければ失敗"}}
    def test_pipes_inside_spaces_are_counted_correctly(self) -> None:
        lines = ["|   a   |   b   |", "|   ---   |   :-:   |", "|  1   |   2  |"]
        result = neo_md_table_column_match_check(lines)
        self.assertTrue(result["ok"])
        self.assertEqual(result["columns"], 2)

    # {"責務":"外側のパイプが無い表も正しく数えることを確かめる","処理":["外側のパイプの無い3行の表を渡す","ok が True、columns が 2 であることを確かめる"],"引数":{"なし":"試験メソッド"},"戻り値":{"型":"なし","内容":"試験の合否"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"合わなければ失敗"}}
    def test_table_without_outer_pipes_is_ok(self) -> None:
        lines = ["a | b", "--- | ---", "1 | 2"]
        result = neo_md_table_column_match_check(lines)
        self.assertTrue(result["ok"])
        self.assertEqual(result["columns"], 2)

    # {"責務":"配置を表す コロン を含む区切り行が正しく認められることを確かめる","処理":["コロン付きの区切り行を含む表を渡す","ok が True であることを確かめる"],"引数":{"なし":"試験メソッド"},"戻り値":{"型":"なし","内容":"試験の合否"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"合わなければ失敗"}}
    def test_alignment_colons_in_separator_are_ok(self) -> None:
        lines = ["| a | b |", "|:---|---:|", "| 1 | 2 |"]
        self.assertTrue(neo_md_table_column_match_check(lines)["ok"])

    # {"責務":"区切り行に使えない文字が有る時に問題になることを確かめる","処理":["区切り行に文字を混ぜた表を渡す","ok が False、2行目の問題が入ることを確かめる"],"引数":{"なし":"試験メソッド"},"戻り値":{"型":"なし","内容":"試験の合否"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"合わなければ失敗"}}
    def test_separator_with_invalid_characters_is_reported(self) -> None:
        lines = ["| a |", "| x |"]
        result = neo_md_table_column_match_check(lines)
        self.assertFalse(result["ok"])
        self.assertTrue(any("2行目" in p for p in result["problems"]))

    # {"責務":"列数が3の表で columns が 3 になることを確かめる","処理":["3列の表を渡す","columns が 3 であることを確かめる"],"引数":{"なし":"試験メソッド"},"戻り値":{"型":"なし","内容":"試験の合否"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"合わなければ失敗"}}
    def test_columns_count_is_header_count(self) -> None:
        result = neo_md_table_column_match_check(["| a | b | c |", "|---|---|---|", "| 1 | 2 | 3 |"])
        self.assertEqual(result["columns"], 3)
        self.assertTrue(result["ok"])

    # {"責務":"問題が複数の行にあれば、すべての行番号が問題に入ることを確かめる","処理":["2つの行の列数が違う表を渡す","problems が2件で、3行目と4行目を含むことを確かめる"],"引数":{"なし":"試験メソッド"},"戻り値":{"型":"なし","内容":"試験の合否"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"合わなければ失敗"}}
    def test_multiple_problem_rows_are_all_reported(self) -> None:
        lines = ["| a | b |", "|---|---|", "| 1 |", "| 1 | 2 | 3 |"]
        result = neo_md_table_column_match_check(lines)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)
        self.assertIn("3行目", result["problems"][0])
        self.assertIn("4行目", result["problems"][1])


# {"責務":"wire 層の run を試験する","処理":["操作の名前、省略、型違い、欠落、値の型違い、変更の有無を確かめる"],"引数":{"なし":"unittest.TestCase を継承する"},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"各メソッドが失敗を報告する"}}
class TestWireMdTableColumnMatchCheck(unittest.TestCase):
    # {"責務":"操作の名前が規定の文字列であることを確かめる","処理":["OP_NAME を読む","期待する文字列と等しいことを確かめる"],"引数":{"なし":"試験メソッド"},"戻り値":{"型":"なし","内容":"試験の合否"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"合わなければ失敗"}}
    def test_op_name(self) -> None:
        self.assertEqual(OP_NAME, "utility_md_table_column_match_check_op")

    # {"責務":"params が省略された時、lines が無いので ValueError になることを確かめる","処理":["引数無しで run を呼ぶ","ValueError が出ることを確かめる"],"引数":{"なし":"試験メソッド"},"戻り値":{"型":"なし","内容":"試験の合否"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"例外が出なければ失敗"}}
    def test_run_omitted_params_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            run()

    # {"責務":"dict 以外の params で TypeError になることを確かめる","処理":["list を渡す","TypeError が出ることを確かめる"],"引数":{"なし":"試験メソッド"},"戻り値":{"型":"なし","内容":"試験の合否"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"例外が出なければ失敗"}}
    def test_run_non_dict_params_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            run([])

    # {"責務":"lines のキーが無い時に ValueError になることを確かめる","処理":["空の dict を渡す","ValueError が出ることを確かめる"],"引数":{"なし":"試験メソッド"},"戻り値":{"型":"なし","内容":"試験の合否"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"例外が出なければ失敗"}}
    def test_run_missing_lines_key_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            run({})

    # {"責務":"lines が list でない時に ValueError になることを確かめる","処理":["文字列を lines として渡す","ValueError が出ることを確かめる"],"引数":{"なし":"試験メソッド"},"戻り値":{"型":"なし","内容":"試験の合否"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"例外が出なければ失敗"}}
    def test_run_lines_not_list_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            run({"lines": "| a |"})

    # {"責務":"要素が str 以外の時に neo 関数の ValueError が伝わることを確かめる","処理":["数値を含む lines を渡す","ValueError が出ることを確かめる"],"引数":{"なし":"試験メソッド"},"戻り値":{"型":"なし","内容":"試験の合否"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"例外が出なければ失敗"}}
    def test_run_non_str_element_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            run({"lines": ["| a |", None]})

    # {"責務":"正しい表で neo 関数の結果を dict のまま返すことを確かめる","処理":["正しい表を渡す","ok が True、columns が 2 の dict が返ることを確かめる"],"引数":{"なし":"試験メソッド"},"戻り値":{"型":"なし","内容":"試験の合否"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"合わなければ失敗"}}
    def test_run_returns_result_dict(self) -> None:
        result = run({"lines": ["| a | b |", "|---|---|", "| 1 | 2 |"]})
        self.assertIsInstance(result, dict)
        self.assertTrue(result["ok"])
        self.assertEqual(result["columns"], 2)

    # {"責務":"列数が違う表で problems が返ることを確かめる","処理":["3行目の列数が違う表を渡す","ok が False、problems に3行目が含まれることを確かめる"],"引数":{"なし":"試験メソッド"},"戻り値":{"型":"なし","内容":"試験の合否"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"合わなければ失敗"}}
    def test_run_reports_mismatch(self) -> None:
        result = run({"lines": ["| a | b |", "|---|---|", "| 1 |"]})
        self.assertFalse(result["ok"])
        self.assertIn("3行目", result["problems"][0])

    # {"責務":"run が params を変更しないことを確かめる","処理":["元の dict を複製して保存する","run を呼ぶ","dict が元の内容と同じことを確かめる"],"引数":{"なし":"試験メソッド"},"戻り値":{"型":"なし","内容":"試験の合否"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"変更されていれば失敗"}}
    def test_run_does_not_mutate_params(self) -> None:
        params = {"lines": ["| a | b |", "|---|---|", "| 1 | 2 |"]}
        before = {"lines": list(params["lines"])}
        run(params)
        self.assertEqual(params, before)

    # {"責務":"余分なキーが有っても無視されることを確かめる","処理":["余分なキーを加えて run を呼ぶ","ok が True であることを確かめる"],"引数":{"なし":"試験メソッド"},"戻り値":{"型":"なし","内容":"試験の合否"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"補足":"合わなければ失敗"}}
    def test_run_ignores_extra_keys(self) -> None:
        result = run({"lines": ["| a |", "|---|"], "extra": 1})
        self.assertTrue(result["ok"])


if __name__ == "__main__":
    unittest.main()
