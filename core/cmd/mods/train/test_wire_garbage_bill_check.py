"""ごみの収集日（wire_garbage_schedule_check）と支払い期限（wire_bill_due_check）の配線の単体試験。

正常系、dict 以外の入力、キーの欠落と型違い、params が変わらないこと、
assist_ops89 の登録（InputError への言い換え）を確かめる。
"""

import copy
import unittest

import trainer
from assist_ops89 import OPS
from bill_due import due_summary
from garbage_schedule import collection_dates
from wire_bill_due_check import OP_NAME as BILL_OP
from wire_bill_due_check import run as bill_run
from wire_garbage_schedule_check import OP_NAME as GARBAGE_OP
from wire_garbage_schedule_check import run as garbage_run


# 試験用の正常なごみのパラメータ。
_GARBAGE_PARAMS = {"start": "2026-12-01", "days_of_week": [0, 3], "until": "2026-12-15"}
# 試験用の正常な支払いのパラメータ。
_BILL_PARAMS = {
    "items": [{"name": "電気", "due": "2026-12-20"}, {"name": "水道", "due": "2026-12-01"}],
    "today": "2026-12-10",
}


# {"責務":"ごみの収集日と支払い期限の配線の試験をまとめる",
#  "処理":["正常系の戻り値を元の関数の結果と比べる","不正な入力の例外を確かめる","params が変わらないことを確かめる","assist_ops89 の登録を確かめる"],
#  "引数":{},
#  "戻り値":"なし（unittest が結果を報告する）",
#  "副作用":"なし",
#  "エラー":"試験が失敗すると AssertionError を出す",
#  "補足":["試験は unittest の標準機能だけで書く"]}
class WireGarbageBillCheckTest(unittest.TestCase):
    # ごみの正常な入力で、戻り値が collection_dates の結果を dates に入れたものと一致することを確かめる。
    def test_garbage_normal_result_matches_collection_dates(self):
        expected = collection_dates("2026-12-01", [0, 3], "2026-12-15")
        self.assertEqual(garbage_run(dict(_GARBAGE_PARAMS)), {"dates": expected})

    # 支払いの正常な入力で、戻り値が due_summary の結果を summary に入れたものと一致することを確かめる。
    def test_bill_normal_result_matches_due_summary(self):
        expected = due_summary(_BILL_PARAMS["items"], "2026-12-10")
        self.assertEqual(bill_run(copy.deepcopy(_BILL_PARAMS)), {"summary": expected})

    # 両方の配線で、dict 以外の入力が TypeError になることを確かめる。
    def test_non_dict_raises_type_error(self):
        for run in (garbage_run, bill_run):
            for bad in (None, [], "2026-12-01", 3):
                with self.subTest(run=run.__module__, value=bad):
                    with self.assertRaises(TypeError):
                        run(bad)

    # ごみで必須キーが欠けた時と型が違う時に、日本語の ValueError になることを確かめる。
    def test_garbage_missing_or_wrong_type_raises_value_error(self):
        for key in ("start", "days_of_week", "until"):
            with self.subTest(missing=key):
                params = dict(_GARBAGE_PARAMS)
                del params[key]
                with self.assertRaises(ValueError):
                    garbage_run(params)
        wrong = [
            ("start", 20261201), ("until", None), ("days_of_week", "0,3"),
        ]
        for key, value in wrong:
            with self.subTest(wrong=key):
                params = dict(_GARBAGE_PARAMS)
                params[key] = value
                with self.assertRaises(ValueError):
                    garbage_run(params)

    # 支払いで必須キーが欠けた時と型が違う時に、日本語の ValueError になることを確かめる。
    def test_bill_missing_or_wrong_type_raises_value_error(self):
        for key in ("items", "today"):
            with self.subTest(missing=key):
                params = dict(_BILL_PARAMS)
                del params[key]
                with self.assertRaises(ValueError):
                    bill_run(params)
        wrong = [("items", {"name": "電気"}), ("today", 20261210)]
        for key, value in wrong:
            with self.subTest(wrong=key):
                params = dict(_BILL_PARAMS)
                params[key] = value
                with self.assertRaises(ValueError):
                    bill_run(params)

    # 値の不正は元の関数の ValueError がそのまま出ることを確かめる（終了日が開始日より前）。
    def test_module_value_error_passes_through(self):
        params = dict(_GARBAGE_PARAMS)
        params["until"] = "2026-11-01"
        with self.assertRaises(ValueError):
            garbage_run(params)

    # params が変わらないことを確かめる。
    def test_params_are_not_mutated(self):
        params = copy.deepcopy(_GARBAGE_PARAMS)
        garbage_run(params)
        self.assertEqual(params, _GARBAGE_PARAMS)
        params = copy.deepcopy(_BILL_PARAMS)
        bill_run(params)
        self.assertEqual(params, _BILL_PARAMS)

    # assist_ops89 が二つの op を登録し、入力の誤りを trainer.InputError にすることを確かめる。
    def test_registry_registers_ops_and_wraps_errors(self):
        self.assertEqual(set(OPS), {GARBAGE_OP, BILL_OP})
        self.assertEqual(OPS[GARBAGE_OP](dict(_GARBAGE_PARAMS)), {"dates": collection_dates("2026-12-01", [0, 3], "2026-12-15")})
        with self.assertRaises(trainer.InputError):
            OPS[BILL_OP]({"items": []})


if __name__ == "__main__":
    unittest.main()
