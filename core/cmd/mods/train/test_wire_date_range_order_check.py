# neo_date_range_order_check と wire_date_range_order_check の動作を unittest で確かめる試験。
# {"責務":"日付範囲の順序検査の neo 関数と wire 層（run・OP_NAME）の振る舞いを検証する",
#  "処理":["neo 関数の判定（順序・同日・逆順・うるう日・実在しない日・形式不正）を確かめる","wire 層の省略・型違い・欠落・dict 以外の扱いを確かめる","params が変更されないことと、日数の数え方を確かめる"],
#  "引数":{"なし":"unittest が直接実行する"},
#  "戻り値":{"型":"なし","内容":"unittest の結果（失敗時は非ゼロ終了）"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"例外":"各テストが期待と違えば AssertionError で失敗する"}}
import unittest

import wire_date_range_order_check as wire
from neo_date_range_order_check import neo_date_range_order_check


class TestNeoDateRangeOrderCheck(unittest.TestCase):
    # {"責務":"開始が終了より前の正しい範囲が ok になることを確かめる","処理":["2026-01-01 から 2026-01-10 を検査する","ok が True で problems が空、days が 10 であることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"例外":"期待と違えば AssertionError"}}
    def test_ordered_range_is_ok(self) -> None:
        result = neo_date_range_order_check("2026-01-01", "2026-01-10")
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])
        self.assertEqual(result["days"], 10)

    # {"責務":"開始と終了が同じ日の時、ok で日数 1 になることを確かめる","処理":["同じ日付を2つ渡す","ok が True で days が 1 であることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"例外":"期待と違えば AssertionError"}}
    def test_same_day_is_ok_with_one_day(self) -> None:
        result = neo_date_range_order_check("2026-05-05", "2026-05-05")
        self.assertTrue(result["ok"])
        self.assertEqual(result["days"], 1)

    # {"責務":"開始が終了より後の時、問題として報告されることを確かめる","処理":["逆順の範囲を検査する","ok が False で problems に 1 件あり、days が None であることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"例外":"期待と違えば AssertionError"}}
    def test_reversed_range_is_problem(self) -> None:
        result = neo_date_range_order_check("2026-03-02", "2026-03-01")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIsNone(result["days"])

    # {"責務":"うるう日が実在する日付として ok になることを確かめる","処理":["2024-02-29 を開始に、2024-03-01 を終了に渡す","ok が True で days が 2 であることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"例外":"期待と違えば AssertionError"}}
    def test_leap_day_is_valid(self) -> None:
        result = neo_date_range_order_check("2024-02-29", "2024-03-01")
        self.assertTrue(result["ok"])
        self.assertEqual(result["days"], 2)

    # {"責務":"存在しない日付（2026-02-30）が例外ではなく問題になることを確かめる","処理":["2026-02-30 を開始に渡す","例外が出ず ok が False で problems に開始日の問題があることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"例外":"例外が出れば失敗する"}}
    def test_nonexistent_date_is_problem_not_exception(self) -> None:
        result = neo_date_range_order_check("2026-02-30", "2026-03-01")
        self.assertFalse(result["ok"])
        self.assertIsNone(result["days"])
        self.assertTrue(any("開始日" in p for p in result["problems"]))

    # {"責務":"形式が不正な日付が問題になることを確かめる","処理":["スラッシュ区切りの日付を終了に渡す","ok が False で problems に終了日の問題があることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"例外":"例外が出れば失敗する"}}
    def test_bad_format_is_problem(self) -> None:
        result = neo_date_range_order_check("2026-01-01", "2026/01/10")
        self.assertFalse(result["ok"])
        self.assertTrue(any("終了日" in p for p in result["problems"]))

    # {"責務":"両方が不正な時、両方の問題が報告されることを確かめる","処理":["両方に不正な文字列を渡す","problems が 2 件であることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"例外":"期待と違えば AssertionError"}}
    def test_both_invalid_reports_two_problems(self) -> None:
        result = neo_date_range_order_check("abc", "2026-13-01")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)

    # {"責務":"全角数字や余分な空白を含む形式を不正として扱うことを確かめる","処理":["前後に空白を付けた日付を渡す","ok が False になることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"例外":"期待と違えば AssertionError"}}
    def test_whitespace_is_not_accepted(self) -> None:
        result = neo_date_range_order_check(" 2026-01-01", "2026-01-02")
        self.assertFalse(result["ok"])

    # {"責務":"days が両端を含む日数として数えられることを確かめる","処理":["1月31日から2月1日を検査する","days が 2 であることを確かめる","12月31日から翌年1月1日を検査する days が 2 であることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"例外":"期待と違えば AssertionError"}}
    def test_days_count_is_inclusive(self) -> None:
        self.assertEqual(neo_date_range_order_check("2026-01-31", "2026-02-01")["days"], 2)
        self.assertEqual(neo_date_range_order_check("2026-12-31", "2027-01-01")["days"], 2)


class TestWireDateRangeOrderCheck(unittest.TestCase):
    # {"責務":"操作の名前が規定の文字列であることを確かめる","処理":["OP_NAME の値を比べる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"例外":"期待と違えば AssertionError"}}
    def test_op_name(self) -> None:
        self.assertEqual(wire.OP_NAME, "utility_date_range_order_check_op")

    # {"責務":"params の省略時に空の dict として扱われ、必須キー欠落で ValueError になることを確かめる","処理":["引数なしで run を呼び ValueError になることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"例外":"期待と違えば AssertionError"}}
    def test_omitted_params_raises_missing_key(self) -> None:
        with self.assertRaises(ValueError):
            wire.run()

    # {"責務":"dict 以外の params で TypeError になることを確かめる","処理":["文字列を params に渡す","TypeError になることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"例外":"期待と違えば AssertionError"}}
    def test_non_dict_params_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            wire.run("2026-01-01")

    # {"責務":"キーの欠落で ValueError になることを確かめる","処理":["end を省いた dict を渡す","ValueError になることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"例外":"期待と違えば AssertionError"}}
    def test_missing_key_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            wire.run({"start": "2026-01-01"})

    # {"責務":"文字列以外の値で ValueError になることを確かめる","処理":["start に整数を渡す","ValueError になることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"例外":"期待と違えば AssertionError"}}
    def test_non_str_type_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            wire.run({"start": 20260101, "end": "2026-01-02"})

    # {"責務":"bool の値が str の型違いとして ValueError になることを確かめる","処理":["end に True を渡す","ValueError になることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"例外":"期待と違えば AssertionError"}}
    def test_bool_value_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            wire.run({"start": "2026-01-01", "end": True})

    # {"責務":"正しい入力で neo の結果が dict のまま返ることを確かめる","処理":["順序の正しい範囲を渡す","ok・days・problems を持つ dict が返ることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"例外":"期待と違えば AssertionError"}}
    def test_valid_params_returns_dict_as_is(self) -> None:
        result = wire.run({"start": "2026-01-01", "end": "2026-01-03"})
        self.assertEqual(result, {"ok": True, "days": 3, "problems": []})

    # {"責務":"逆順の入力で問題が結果に含まれることを確かめる","処理":["逆順の範囲を渡す","ok が False であることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"例外":"期待と違えば AssertionError"}}
    def test_reversed_params_reports_problem(self) -> None:
        result = wire.run({"start": "2026-01-03", "end": "2026-01-01"})
        self.assertFalse(result["ok"])

    # {"責務":"params が変更されないことを確かめる","処理":["余分なキーを含む dict を渡す","呼び出し前後で dict の内容が同じであることを確かめる"],"引数":{"self":"unittest のテストケース"},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"例外":"期待と違えば AssertionError"}}
    def test_params_not_mutated(self) -> None:
        params = {"start": "2026-01-01", "end": "2026-01-02", "extra": 1}
        before = dict(params)
        wire.run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
