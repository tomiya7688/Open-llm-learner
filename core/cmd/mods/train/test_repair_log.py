#!/usr/bin/env python3
# 修理の記録と期限の一覧（repair_log）の試験: 対象ごとの回数と費用、基準日からの期限切れ・期限間近の判定、基準日の扱い、不正な入力の ValueError。
# {"責務":{"RepairLogTest":"summarize_repairs が設計どおりに集計・判定し、不正な入力を ValueError で止めることを確かめる"},
#  "処理":["対象ごとの回数と費用を確かめる","期限切れ・期限間近・範囲外の判定を確かめる","基準日と同じ日・30 日・31 日の境界を確かめる","基準日を引数で受け、今日の日付を使わないことを確かめる","不正な入力を ValueError にすることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import datetime
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import repair_log  # noqa: E402

BASE = "2026-06-01"


def _row(**kw):
    # {"責務":{"_row":"試験用の修理の行を一つ作る"},"処理":["既定の値に与えた項目を上書きする"],"引数":{"kw":"上書きする項目"},"戻り値":"dict","副作用":{}}
    row = {"date": "2026-05-01", "target": "洗濯機", "content": "ベルト交換", "cost": 3000, "warranty_until": None}
    row.update(kw)
    return row


class RepairLogTest(unittest.TestCase):
    # {"責務":{"RepairLogTest":"修理の記録と期限の一覧の試験"},"処理":["集計と期限の判定を確かめる","不正な入力の例外を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_count_and_cost_by_target(self):
        # {"責務":{"test_count_and_cost_by_target":"対象ごとの回数と費用の合計を確かめる"},"処理":["同じ対象の行を合計する"],"引数":[],"戻り値":[],"副作用":{}}
        rows = [
            _row(cost=3000),
            _row(date="2026-04-01", content="モーター", cost=12000.5),
            _row(target="冷蔵庫", cost=0),
        ]
        out = repair_log.summarize_repairs(rows, BASE)
        self.assertEqual(out["by_target"]["洗濯機"], {"count": 2, "cost": 15000.5})
        self.assertEqual(out["by_target"]["冷蔵庫"], {"count": 1, "cost": 0.0})
        self.assertEqual(list(out["by_target"].keys()), ["冷蔵庫", "洗濯機"])

    def test_expired_and_expiring_soon(self):
        # {"責務":{"test_expired_and_expiring_soon":"基準日から見た期限切れと期限間近の振り分けを確かめる"},"処理":["期限切れ・期限間近・範囲外の行を一つずつ作る"],"引数":[],"戻り値":[],"副作用":{}}
        rows = [
            _row(target="A", warranty_until="2026-05-31"),  # 1 日前: 期限切れ
            _row(target="B", warranty_until="2026-06-15"),  # 14 日後: 期限間近
            _row(target="C", warranty_until="2027-01-01"),  # 範囲外
            _row(target="D"),                               # 保証なし: 一覧に入らない
        ]
        out = repair_log.summarize_repairs(rows, BASE)
        self.assertEqual(out["warranty"]["expired"], [
            {"target": "A", "warranty_until": "2026-05-31", "days_left": -1},
        ])
        self.assertEqual(out["warranty"]["expiring_soon"], [
            {"target": "B", "warranty_until": "2026-06-15", "days_left": 14},
        ])

    def test_boundaries(self):
        # {"責務":{"test_boundaries":"基準日当日・30 日後・31 日後の境界を確かめる"},"処理":["同じ日は期限間近、30 日後も期限間近、31 日後は範囲外、前日は期限切れ"],"引数":[],"戻り値":[],"副作用":{}}
        rows = [
            _row(target="同日", warranty_until="2026-06-01"),
            _row(target="30日後", warranty_until="2026-07-01"),
            _row(target="31日後", warranty_until="2026-07-02"),
            _row(target="前日", warranty_until="2026-05-31"),
        ]
        out = repair_log.summarize_repairs(rows, BASE)
        soon = [x["target"] for x in out["warranty"]["expiring_soon"]]
        expired = [x["target"] for x in out["warranty"]["expired"]]
        self.assertEqual(soon, ["同日", "30日後"])
        self.assertEqual(expired, ["前日"])

    def test_as_of_is_an_argument_not_today(self):
        # {"責務":{"test_as_of_is_an_argument_not_today":"基準日を変えると判定が変わり、今日の日付に依らないことを確かめる"},"処理":["同じ行を 2 つの基準日で判定する","date の実体でも基準日を受けることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        rows = [_row(warranty_until="2026-06-10")]
        early = repair_log.summarize_repairs(rows, "2026-06-01")
        late = repair_log.summarize_repairs(rows, datetime.date(2026, 6, 20))
        self.assertEqual(len(early["warranty"]["expiring_soon"]), 1)
        self.assertEqual(len(late["warranty"]["expired"]), 1)
        self.assertEqual(late["warranty"]["expired"][0]["days_left"], -10)

    def test_sort_order_is_deadline_then_target(self):
        # {"責務":{"test_sort_order_is_deadline_then_target":"一覧が期限の早い順、同じ期限なら対象名の順になることを確かめる"},"処理":["期限と対象名を入れ替えて並べる"],"引数":[],"戻り値":[],"副作用":{}}
        rows = [
            _row(target="乾燥機", warranty_until="2026-06-20"),
            _row(target="炊飯器", warranty_until="2026-06-10"),
            _row(target="掃除機", warranty_until="2026-06-10"),
        ]
        out = repair_log.summarize_repairs(rows, BASE)
        self.assertEqual([x["target"] for x in out["warranty"]["expiring_soon"]],
                         ["掃除機", "炊飯器", "乾燥機"])

    def test_empty_rows(self):
        # {"責務":{"test_empty_rows":"行が空なら集計と一覧が空になることを確かめる"},"処理":["空の list を渡す"],"引数":[],"戻り値":[],"副作用":{}}
        out = repair_log.summarize_repairs([], BASE)
        self.assertEqual(out, {"by_target": {}, "warranty": {"expired": [], "expiring_soon": []}})

    def test_does_not_mutate_input(self):
        # {"責務":{"test_does_not_mutate_input":"引数の行を書き換えないことを確かめる"},"処理":["行の dict を複製して比べる"],"引数":[],"戻り値":[],"副作用":{}}
        rows = [_row(warranty_until="2026-06-10")]
        before = [dict(r) for r in rows]
        repair_log.summarize_repairs(rows, BASE)
        self.assertEqual(rows, before)

    def test_invalid_inputs_raise_value_error(self):
        # {"責務":{"test_invalid_inputs_raise_value_error":"不正な入力が ValueError になることを確かめる"},"処理":["list でない行・基準日の不正・項目の欠け・空の対象・bool の費用などを順に渡す"],"引数":[],"戻り値":[],"副作用":{}}
        # (行の列, 基準日) の組
        cases = [
            ("not a list", BASE),
            ([["2026-05-01", "洗濯機"]], BASE),
            ([{"date": "2026-05-01", "target": "洗濯機", "content": "x"}], BASE),
            ([_row(target="")], BASE),
            ([_row(target="   ")], BASE),
            ([_row(date="2026/05/01")], BASE),
            ([_row(warranty_until="2026-02-30")], BASE),
            ([_row(cost=True)], BASE),
            ([_row(cost="3000")], BASE),
            ([_row(cost=float("nan"))], BASE),
            ([], "2026/06/01"),
            ([], None),
        ]
        for rows, as_of in cases:
            with self.subTest(rows=rows, as_of=as_of):
                with self.assertRaises(ValueError):
                    repair_log.summarize_repairs(rows, as_of)


if __name__ == "__main__":
    unittest.main()
