# CSV ヘッダー列名検査の neo 関数と wire 層（run）の動作を確かめる単体試験。
# {"責務":"neo_csv_header_unique_check と wire_csv_header_unique_check の正常系と異常系を確かめる","処理":["neo 関数の判定（一意、重複、前後空白、大文字小文字、空の列名、空の一覧、型違い）を確かめる","wire の run の入力検査（省略、dict 以外、キー欠落、型違い）を確かめる","params が変更されないことを確かめる"],"引数":{"なし":"unittest から読み込まれる"},"戻り値":{"型":"なし","内容":"unittest の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"試験の失敗は unittest の失敗として報告する"}}
import unittest

from neo_csv_header_unique_check import neo_csv_header_unique_check
import wire_csv_header_unique_check as wire


# neo 関数と wire 層の試験をまとめるテストケース
class TestWireCsvHeaderUniqueCheck(unittest.TestCase):

    # {"責務":"一意な列名が ok True で返ることを確かめる","処理":["重複の無い 3 列を neo 関数に渡す","ok、columns、problems を確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし（assert で判定）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"期待と違う時"}}
    def test_unique_header_is_ok(self) -> None:
        result = neo_csv_header_unique_check(["a", "b", "c"])
        self.assertEqual(result, {"ok": True, "columns": 3, "problems": []})

    # {"責務":"重複した列名が問題になり、列番号が並ぶことを確かめる","処理":["a が 1 番目と 3 番目にある list を渡す","問題が 1 件で、列番号の一覧を含むことを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし（assert で判定）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"期待と違う時"}}
    def test_duplicate_reports_indexes(self) -> None:
        result = neo_csv_header_unique_check(["a", "b", "a"])
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("(列 1, 3)", result["problems"][0])

    # {"責務":"前後の空白を除いて同じになる列名が重複と判定されることを確かめる","処理":["' a' と 'a ' を含む list を渡す","重複の問題になることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし（assert で判定）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"期待と違う時"}}
    def test_duplicate_after_strip(self) -> None:
        result = neo_csv_header_unique_check([" a", "a "])
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # {"責務":"大文字と小文字だけが違う列名は重複にしないことを確かめる","処理":["'A' と 'a' を含む list を渡す","ok が True になることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし（assert で判定）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"期待と違う時"}}
    def test_case_difference_is_not_duplicate(self) -> None:
        result = neo_csv_header_unique_check(["A", "a"])
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # {"責務":"空の列名が 1 始まりの列番号つきの問題になることを確かめる","処理":["2 番目が空文字の list を渡す","列 2 の問題が出ることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし（assert で判定）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"期待と違う時"}}
    def test_empty_name_reports_index(self) -> None:
        result = neo_csv_header_unique_check(["a", "", "c"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["列 2: 列名が空です"])

    # {"責務":"空白だけの列名も空として扱うことを確かめる","処理":["空白だけの 1 番目を含む list を渡す","列 1 の空の問題が出ることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし（assert で判定）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"期待と違う時"}}
    def test_whitespace_only_name_is_empty(self) -> None:
        result = neo_csv_header_unique_check(["   ", "b"])
        self.assertEqual(result["problems"], ["列 1: 列名が空です"])

    # {"責務":"空の list が ok False と決まった文で返ることを確かめる","処理":["空の list を渡す","ok、columns、problems を確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし（assert で判定）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"期待と違う時"}}
    def test_empty_list(self) -> None:
        result = neo_csv_header_unique_check([])
        self.assertEqual(result, {"ok": False, "columns": 0, "problems": ["ヘッダーが空です"]})

    # {"責務":"要素に str 以外があると ValueError になることを確かめる","処理":["数値を含む list を neo 関数に渡す","ValueError が出ることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし（assert で判定）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"例外が出ない時"}}
    def test_non_str_element_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            neo_csv_header_unique_check(["a", 1])

    # {"責務":"列数が要素数と一致することを確かめる","処理":["4 列の list を渡す","columns が 4 になることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし（assert で判定）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"期待と違う時"}}
    def test_columns_count(self) -> None:
        result = neo_csv_header_unique_check(["w", "x", "y", "z"])
        self.assertEqual(result["columns"], 4)

    # {"責務":"run で header が無いと ValueError になることを確かめる（省略と空の dict の両方）","処理":["params を省略して run を呼ぶ","空の dict を渡して run を呼ぶ","どちらも ValueError になることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし（assert で判定）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"例外が出ない時"}}
    def test_missing_key_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            wire.run()
        with self.assertRaises(ValueError):
            wire.run({})

    # {"責務":"header が list でない時に run が ValueError になることを確かめる","処理":["文字列の header を渡す","ValueError が出ることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし（assert で判定）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"例外が出ない時"}}
    def test_header_not_list_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            wire.run({"header": "a,b"})

    # {"責務":"params が dict でない時に run が TypeError になることを確かめる","処理":["list を params に渡す","TypeError が出ることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし（assert で判定）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"例外が出ない時"}}
    def test_non_dict_params_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            wire.run(["a"])

    # {"責務":"run が neo 関数の結果を dict のまま返すことを確かめる","処理":["重複のある header を渡す","neo 関数と同じ結果であることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし（assert で判定）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"期待と違う時"}}
    def test_run_returns_dict_as_is(self) -> None:
        result = wire.run({"header": ["a", "a"]})
        self.assertEqual(result, neo_csv_header_unique_check(["a", "a"]))
        self.assertFalse(result["ok"])

    # {"責務":"OP_NAME が決められた名前であることを確かめる","処理":["OP_NAME を読む","期待する文字列と比べる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし（assert で判定）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"期待と違う時"}}
    def test_op_name(self) -> None:
        self.assertEqual(wire.OP_NAME, "utility_csv_header_unique_check_op")

    # {"責務":"run が params を変更しないことを確かめる","処理":["header を含む params を作る","run の前後で params の内容を比べる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし（assert で判定）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"内容が変わった時"}}
    def test_params_not_mutated(self) -> None:
        params = {"header": ["a", "b", "a"]}
        before = {"header": list(params["header"])}
        wire.run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
