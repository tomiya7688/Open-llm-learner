# boiler_inspection_cycle（U5016）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"ボイラー点検の周期の計算と、拒否する入力を試験する"}}
import datetime
import unittest

from boiler_inspection_cycle import boiler_inspection_cycle


class BoilerInspectionCycleTest(unittest.TestCase):
    # {"責務":{"BoilerInspectionCycleTest":"boiler_inspection_cycle の点検日と区分、拒否する入力を試験する"}}

    # 試験名: 使用時間の累計が規定の時間を超えた日に点検となり、燃料ごとに規定の時間を変える
    def test_inspection_day_depends_on_fuel_limit(self):
        install = datetime.date(2026, 1, 1)
        # 一日 10 時間の灯油は、2000 / 10 = 200 日で規定を超えるため、201 日後の点検となる
        result = boiler_inspection_cycle(install, 10, "灯油", install)
        self.assertEqual(result["next_inspection_date"], datetime.date(2026, 1, 1) + datetime.timedelta(days=201))
        self.assertEqual(result["days_until"], 201)
        # 同じ使用時間でもガスは規定が 3000 時間のため、301 日後の点検となる
        result = boiler_inspection_cycle(install, 10, "ガス", install)
        self.assertEqual(result["days_until"], 301)
        # 重油は灯油と同じ規定の時間となる
        result = boiler_inspection_cycle(install, 10, "重油", install)
        self.assertEqual(result["days_until"], 201)
        self.assertEqual(result["kind"], "定期点検")

    # 試験名: 判定日が据え付けより後でも、残りの日数を判定日から数える
    def test_days_until_counts_from_as_of_date(self):
        install = datetime.date(2026, 1, 1)
        as_of = install + datetime.timedelta(days=100)
        # 灯油で一日 10 時間は 201 日後に点検なので、判定日からは 101 日後となる
        result = boiler_inspection_cycle(install, 10, "灯油", as_of)
        self.assertEqual(result["days_until"], 101)
        self.assertEqual(result["next_inspection_date"], install + datetime.timedelta(days=201))

    # 試験名: 規定の時間を過ぎている時は期限超過とし、判定日を点検の日とする
    def test_overdue_returns_as_of_date_as_urgent(self):
        install = datetime.date(2026, 1, 1)
        as_of = install + datetime.timedelta(days=300)
        result = boiler_inspection_cycle(install, 10, "灯油", as_of)
        self.assertEqual(result["next_inspection_date"], as_of)
        self.assertEqual(result["days_until"], 0)
        self.assertEqual(result["kind"], "期限超過（直ちに点検）")

    # 試験名: 結果の単位（日）と表示の文の形を確かめる
    def test_unit_and_text_form(self):
        install = datetime.date(2026, 1, 1)
        result = boiler_inspection_cycle(install, 10, "灯油", install)
        self.assertEqual(result["unit"], "日")
        self.assertEqual(result["text"], "次の点検は 2026-07-21（あと 201 日、定期点検）")

    # 試験名: 負の値や範囲外の一日の使用時間は拒否する
    def test_rejects_out_of_range_hours(self):
        install = datetime.date(2026, 1, 1)
        # 負の使用時間
        with self.assertRaises(ValueError):
            boiler_inspection_cycle(install, -1, "灯油", install)
        # 0 時間は点検の日が定まらないため拒否する
        with self.assertRaises(ValueError):
            boiler_inspection_cycle(install, 0, "灯油", install)
        # 24 時間を超える
        with self.assertRaises(ValueError):
            boiler_inspection_cycle(install, 25, "灯油", install)
        # 数値でない、または無限大
        with self.assertRaises(ValueError):
            boiler_inspection_cycle(install, "10", "灯油", install)
        with self.assertRaises(ValueError):
            boiler_inspection_cycle(install, float("inf"), "灯油", install)

    # 試験名: 表にない燃料、判定日が据え付けより前、日付の型の誤りは拒否する
    def test_rejects_unknown_fuel_and_bad_dates(self):
        install = datetime.date(2026, 1, 1)
        # 表にない燃料
        with self.assertRaises(ValueError):
            boiler_inspection_cycle(install, 10, "薪", install)
        # 判定日が据え付けの日より前
        with self.assertRaises(ValueError):
            boiler_inspection_cycle(install, 10, "灯油", install - datetime.timedelta(days=1))
        # 日付ではなく文字列
        with self.assertRaises(ValueError):
            boiler_inspection_cycle("2026-01-01", 10, "灯油", install)


if __name__ == "__main__":
    unittest.main()
