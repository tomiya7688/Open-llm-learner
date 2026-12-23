#!/usr/bin/env python3
# 段ボール一覧（wire_moving_boxes_check）と返却期限（wire_rental_due_check）の wire の試験（unittest）。
# 正常系（並びと一覧）、必須キー欠落・型違い（ValueError）、params の型違い（TypeError）、中身の不正の伝播、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"WireMovingRentalTest":"二つの wire の run と OP_NAME が設計どおりで、不正な入力を TypeError・ValueError にすることを確かめる"},
#  "処理":["段ボール一覧の並びと検査を確かめる","返却期限の判定と検査を確かめる","params の型違いと変更されないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wire_moving_boxes_check as moving  # noqa: E402
import wire_rental_due_check as rental  # noqa: E402


# {"責務":"段ボール一覧の wire の振る舞いを確かめる","処理":["正常系の並びを確かめる","欠落・型違い・中身の不正を確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
class TestWireMovingBoxesCheck(unittest.TestCase):
    # {"責務":"段ボール一覧の正常系の並びを確かめる","処理":["箱順と部屋順の並びを確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_sorts_by_box_and_room(self):
        rows = [
            {"box": "B2", "room": "台所", "contents": "皿"},
            {"box": "B1", "room": "寝室", "contents": "服"},
        ]
        result = moving.run({"rows": rows})
        self.assertEqual([r["box"] for r in result["by_box"]], ["B1", "B2"])
        self.assertEqual(result["by_room"], {"台所": ["B2"], "寝室": ["B1"]})

    # {"責務":"空の一覧が空の結果になることを確かめる","処理":["空の list を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_empty_rows(self):
        self.assertEqual(moving.run({"rows": []}), {"by_box": [], "by_room": {}})

    # {"責務":"rows の欠落が ValueError になることを確かめる","処理":["rows を持たない dict を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_missing_rows_raises_value_error(self):
        with self.assertRaisesRegex(ValueError, "必須のキーがありません: rows"):
            moving.run({})

    # {"責務":"rows が list でない時の型違いが ValueError になることを確かめる","処理":["文字列・bool・dict を rows に入れて渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_wrong_type_rows_raises_value_error(self):
        for bad in ("box", True, {"box": "B1"}):
            with self.subTest(bad=bad):
                with self.assertRaisesRegex(ValueError, "rows は list"):
                    moving.run({"rows": bad})

    # {"責務":"行の中身の不正（項目の欠落・重複）が ValueError として伝わることを確かめる","処理":["項目が欠けた行と箱番号が重複した行を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_invalid_row_content_raises_value_error(self):
        with self.assertRaises(ValueError):
            moving.run({"rows": [{"box": "B1", "room": "寝室"}]})
        with self.assertRaises(ValueError):
            moving.run({"rows": [
                {"box": "B1", "room": "寝室", "contents": "a"},
                {"box": "B1", "room": "台所", "contents": "b"},
            ]})

    # {"責務":"params が dict でない時に TypeError になることを確かめる","処理":["list・None・文字列を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_non_dict_params_raises_type_error(self):
        for bad in ([], None, "rows"):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    moving.run(bad)

    # {"責務":"OP_NAME の値を確かめる","処理":["定数の値を比べる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_op_name(self):
        self.assertEqual(moving.OP_NAME, "utility_moving_boxes_op")


# {"責務":"返却期限の wire の振る舞いを確かめる","処理":["正常系の判定を確かめる","欠落・型違い・中身の不正を確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
class TestWireRentalDueCheck(unittest.TestCase):
    # {"責務":"期限を過ぎた品が一覧に入ることを確かめる","処理":["貸出日と日数から期限が今日より前の品を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_lists_overdue_item(self):
        result = rental.run({
            "loans": [{"item": "ドリル", "lent_on": "2026-01-01", "days": 10}],
            "today": "2026-02-01",
        })
        self.assertEqual(result, {"overdue": [{"item": "ドリル", "due": "2026-01-11"}]})

    # {"責務":"期限の日が今日と同じ時は期限切れにしないことを確かめる","処理":["返却予定日が今日の品を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_due_today_is_not_overdue(self):
        result = rental.run({
            "loans": [{"item": "はしご", "lent_on": "2026-01-01", "days": 10}],
            "today": "2026-01-11",
        })
        self.assertEqual(result, {"overdue": []})

    # {"責務":"loans の欠落と型違いが ValueError になることを確かめる","処理":["loans を省く・文字列にする"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_missing_or_wrong_loans(self):
        with self.assertRaisesRegex(ValueError, "必須のキーがありません: loans"):
            rental.run({"today": "2026-01-01"})
        with self.assertRaisesRegex(ValueError, "loans の型が合いません"):
            rental.run({"loans": "x", "today": "2026-01-01"})

    # {"責務":"today の欠落と型違いが ValueError になることを確かめる","処理":["today を省く・整数にする"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_missing_or_wrong_today(self):
        with self.assertRaisesRegex(ValueError, "必須のキーがありません: today"):
            rental.run({"loans": []})
        with self.assertRaisesRegex(ValueError, "today の型が合いません"):
            rental.run({"loans": [], "today": 20260101})

    # {"責務":"貸し出しの中身や日付の不正が ValueError として伝わることを確かめる","処理":["日数が 0 の貸し出しと形の違う日付を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_invalid_content_raises_value_error(self):
        with self.assertRaises(ValueError):
            rental.run({"loans": [{"item": "a", "lent_on": "2026-01-01", "days": 0}], "today": "2026-01-02"})
        with self.assertRaises(ValueError):
            rental.run({"loans": [], "today": "2026/01/02"})

    # {"責務":"params が dict でない時に TypeError になることを確かめる","処理":["list・None を渡す"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_non_dict_params_raises_type_error(self):
        for bad in ([], None):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    rental.run(bad)

    # {"責務":"run が params を変更しないことを確かめる","処理":["深いコピーと呼び出し後の内容を比べる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_run_does_not_mutate_params(self):
        params = {"loans": [{"item": "a", "lent_on": "2026-01-01", "days": 3}], "today": "2026-02-01"}
        before = copy.deepcopy(params)
        rental.run(params)
        self.assertEqual(params, before)

    # {"責務":"OP_NAME の値を確かめる","処理":["定数の値を比べる"],"引数":{},"戻り値":{"型":"なし","内容":"試験の結果"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
    def test_op_name(self):
        self.assertEqual(rental.OP_NAME, "utility_rental_due_op")


if __name__ == "__main__":
    unittest.main()
