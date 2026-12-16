#!/usr/bin/env python3
# 週の予定の試験: 曜日の順・同じ曜日の入力順・空の曜日・不正な入力。
# {"責務":{"TestWeekPlan":"plan_by_weekday が曜日の順に予定を並べ、不正な入力を拒否することを確かめる"},"処理":["月曜から日曜の順に並ぶことを確かめる","同じ曜日は入力の順を保つことを確かめる","予定の無い曜日が空の一覧になることを確かめる","不正な入力で ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import week_plan  # noqa: E402


class TestWeekPlan(unittest.TestCase):
    # {"責務":{"TestWeekPlan":"週の予定の並べ替えの試験をまとめる"},"処理":["正常系と異常系の試験を実行する"],"引数":[],"戻り値":[],"副作用":{}}

    def test_月曜から日曜の順に並べる(self):
        # 入力の順がばらばらでも、結果は月曜から日曜の七件の順になる
        plan = week_plan.plan_by_weekday([("ジム", "金"), ("買い物", "月")])
        self.assertEqual([day for day, _ in plan], ["月", "火", "水", "木", "金", "土", "日"])

    def test_同じ曜日は入力の順を保つ(self):
        # 月曜の二件は、入力で先に書いた「歯医者」が先に並ぶ
        plan = dict(week_plan.plan_by_weekday([("歯医者", "月"), ("会議", "火"), ("買い物", "月")]))
        self.assertEqual(plan["月"], ["歯医者", "買い物"])
        self.assertEqual(plan["火"], ["会議"])

    def test_予定の無い曜日は空の一覧になる(self):
        # 予定が無い日は空の一覧を持つ
        plan = dict(week_plan.plan_by_weekday([("映画", "日")]))
        self.assertEqual(plan["水"], [])
        self.assertEqual(plan["日"], ["映画"])

    def test_不正な入力はValueErrorにする(self):
        # 曜日の表記が違う、名前が空、組でない、一覧でないものは拒否する
        cases = [
            [("会議", "Mon")],
            [("会議", "月曜")],
            [("", "月")],
            [("会議",)],
            [("会議", "月", "火")],
            ("会議", "月"),
        ]
        for items in cases:
            with self.subTest(items=items):
                with self.assertRaises(ValueError):
                    week_plan.plan_by_weekday(items)


if __name__ == "__main__":
    unittest.main()
