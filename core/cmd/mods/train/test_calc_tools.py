# 計算部品（U2201）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"各計算部品の結果と、不正な入力の拒否を確かめる"},
#  "処理":["割り勘・税・割引・原価・家計・年金・保険料・所得税・換算・有効数字・分量・路線価・材積・寄付・当番を確かめる","不正な入力が ValueError になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest
from decimal import Decimal

import calc_tools as ct


# {"責務":{"CalcToolsTest":"calc_tools の各関数の結果と拒否の動作を検査する unittest の試験群"}}
class CalcToolsTest(unittest.TestCase):

    # {"責務":{"test_split_bill_rounding":"割り勘の一人分と差額が、端数の扱いどおりになることを確かめる"}}
    def test_split_bill_rounding(self):
        r = ct.split_bill(10000, 3, "切り捨て")
        self.assertEqual((r["一人分"], r["差額"]), (3333, 1))
        r = ct.split_bill(10000, 3, "切り上げ")
        self.assertEqual((r["一人分"], r["差額"]), (3334, -2))
        r = ct.split_bill(10000, 3, "四捨五入")
        self.assertEqual((r["一人分"], r["差額"]), (3333, 1))
        r = ct.split_bill(1000, 4)
        self.assertEqual((r["一人分"], r["差額"]), (250, 0))

    # {"責務":{"test_split_bill_unit":"割り勘の丸める単位（10 円）が効くことを確かめる"}}
    def test_split_bill_unit(self):
        r = ct.split_bill(1000, 3, "切り上げ", 10)
        self.assertEqual(r["一人分"], 340)
        self.assertEqual(r["差額"], -20)
        self.assertIn("¥340", r["表示"])

    # {"責務":{"test_tax_included":"税込価格が税率と端数の扱いどおりに求まることを確かめる"}}
    def test_tax_included(self):
        r = ct.tax_included(1000, 0.1)
        self.assertEqual((r["税込"], r["税額"]), (1100, 100))
        self.assertEqual(ct.tax_included(333, 0.08)["税込"], 360)
        self.assertEqual(ct.tax_included(1234, 0.1, "切り捨て", 10)["税込"], 1350)

    # {"責務":{"test_tax_excluded":"税込価格から税抜価格と税額が求まることを確かめる"}}
    def test_tax_excluded(self):
        r = ct.tax_excluded(1100, 0.1)
        self.assertEqual((r["税抜"], r["税額"]), (1000, 100))
        r = ct.tax_excluded(1000, 0.1)
        self.assertEqual((r["税抜"], r["税額"]), (909, 91))

    # {"責務":{"test_discount_price":"割引後の価格と割引額が求まることを確かめる"}}
    def test_discount_price(self):
        r = ct.discount_price(1000, 0.3)
        self.assertEqual((r["割引後"], r["割引額"]), (700, 300))
        self.assertEqual(ct.discount_price(999, 0.15, "切り上げ", 10)["割引後"], 850)
        self.assertEqual(ct.discount_price(999, 0.15, "切り捨て")["割引後"], 849)

    # {"責務":{"test_margin_info":"利益と利益率が求まり、表示が百分率になることを確かめる"}}
    def test_margin_info(self):
        r = ct.margin_info(700, 1000)
        self.assertEqual(r["利益"], 300)
        self.assertEqual(r["利益率"], Decimal("0.3"))
        self.assertEqual(r["表示"], "30.0%")

    # {"責務":{"test_price_for_margin":"目標の利益率から売価が求まることを確かめる"}}
    def test_price_for_margin(self):
        self.assertEqual(ct.price_for_margin(700, 0.3), 1000)

    # {"責務":{"test_household_balance":"収入・支出の合計と収支が求まることを確かめる"}}
    def test_household_balance(self):
        r = ct.household_balance({"給料": 300000, "副業": 20000}, {"家賃": 80000, "食費": 50000})
        self.assertEqual((r["収入合計"], r["支出合計"], r["収支"]), (320000, 130000, 190000))

    # {"責務":{"test_pension_total":"年金の月額と月数から総額が求まることを確かめる"}}
    def test_pension_total(self):
        self.assertEqual(ct.pension_total(65000, 12)["総額"], 780000)

    # {"責務":{"test_social_insurance":"呼び出し側の率で各保険料と合計が求まることを確かめる"}}
    def test_social_insurance(self):
        r = ct.social_insurance(300000, [("健康保険", 0.05), ("厚生年金", 0.0915)])
        self.assertEqual(r["内訳"], {"健康保険": 15000, "厚生年金": 27450})
        self.assertEqual(r["合計"], 42450)
        self.assertEqual(r["差引"], 257550)

    # {"責務":{"test_income_tax":"速算表の段を選び、税額と 0 未満の扱いを確かめる"}}
    def test_income_tax(self):
        # 試験用の表（例）。実際の税率は呼び出し側が渡す
        table = [(1950000, 0.05, 0), (3300000, 0.10, 97500), (None, 0.20, 427500)]
        self.assertEqual(ct.income_tax(1950000, table)["所得税"], 97500)
        self.assertEqual(ct.income_tax(3000000, table)["所得税"], 202500)
        self.assertEqual(ct.income_tax(0, table)["所得税"], 0)
        self.assertEqual(ct.income_tax(5000000, table)["税率"], Decimal("0.20"))

    # {"責務":{"test_convert_currency":"換算率と桁数で換算後の額が求まることを確かめる"}}
    def test_convert_currency(self):
        self.assertEqual(ct.convert_currency(100, 0.0067, 2)["換算後"], Decimal("0.67"))
        self.assertEqual(ct.convert_currency(1000, 0.0067)["換算後"], 7)

    # {"責務":{"test_significant_figures":"有効数字の桁数に揃えた文字列になることを確かめる"}}
    def test_significant_figures(self):
        self.assertEqual(ct.significant_figures(3.14159, 3), "3.14")
        self.assertEqual(ct.significant_figures(0.0012345, 3), "0.00123")
        self.assertEqual(ct.significant_figures(9.996, 3), "10.0")
        self.assertEqual(ct.significant_figures(1234567, 2), "1200000")
        self.assertEqual(ct.significant_figures(0, 3), "0.00")
        self.assertEqual(ct.significant_figures(-2.5, 1), "-3")

    # {"責務":{"test_convert_unit":"単位の係数の表で分量が換算されることを確かめる"}}
    def test_convert_unit(self):
        table = {"g": 1, "kg": 1000, "mg": Decimal("0.001")}
        self.assertEqual(ct.convert_unit(2, "kg", "g", table), 2000)
        self.assertEqual(ct.convert_unit(1, "g", "kg", table), Decimal("0.001"))

    # {"責務":{"test_road_value":"路線価・面積・補正率から評価額が求まることを確かめる"}}
    def test_road_value(self):
        r = ct.road_value(300000, 100, 0.9)
        self.assertEqual(r["評価額"], 27000000)

    # {"責務":{"test_volume_m3":"寸法（mm）と本数から材積（m3）が求まることを確かめる"}}
    def test_volume_m3(self):
        self.assertEqual(ct.volume_m3(100, 100, 3000)["材積m3"], Decimal("0.03"))
        self.assertEqual(ct.volume_m3(100, 100, 3000, 10)["材積m3"], Decimal("0.3"))

    # {"責務":{"test_sum_donations":"寄付の件数・合計・人別の額が集計されることを確かめる"}}
    def test_sum_donations(self):
        r = ct.sum_donations([("A", 1000), ("B", 2000), ("A", 3000)])
        self.assertEqual((r["件数"], r["合計"]), (3, 6000))
        self.assertEqual(r["人別"], {"A": 4000, "B": 2000})

    # {"責務":{"test_assign_duty":"当番が回数の差 1 以内で均等に並び、同じ種なら同じ結果になることを確かめる"}}
    def test_assign_duty(self):
        names = ["A", "B", "C"]
        r = ct.assign_duty(names, 7, seed=1)
        self.assertEqual(len(r["順番"]), 7)
        counts = sorted(r["回数"].values())
        self.assertLessEqual(counts[-1] - counts[0], 1)
        self.assertEqual(sum(r["回数"].values()), 7)
        self.assertEqual(ct.assign_duty(names, 7, seed=1), r)
        # 最初の一巡には全員が一度ずつ入る
        self.assertEqual(set(r["順番"][:3]), set(names))

    # {"責務":{"test_rejects_bad_input":"不正な入力が ValueError になることを確かめる"}}
    def test_rejects_bad_input(self):
        bad_calls = [
            lambda: ct.split_bill(-1, 2),
            lambda: ct.split_bill(100, 0),
            lambda: ct.split_bill(100, 2, "切り飛ばし"),
            lambda: ct.split_bill(100, True),
            lambda: ct.tax_included(100, float("nan")),
            lambda: ct.tax_excluded("abc", 0.1),
            lambda: ct.discount_price(100, 1.5),
            lambda: ct.margin_info(100, 0),
            lambda: ct.price_for_margin(100, 1),
            lambda: ct.household_balance({"": 1}, {}),
            lambda: ct.social_insurance(100, [("健康保険", 2)]),
            lambda: ct.income_tax(100, [(None, 0.1, 0), (10, 0.2, 0)]),
            lambda: ct.income_tax(100, [(10, 0.1, 0)]),
            lambda: ct.convert_currency(100, 0, 2),
            lambda: ct.significant_figures(1, 0),
            lambda: ct.convert_unit(1, "g", "kg", {"g": 1}),
            lambda: ct.road_value(100, 0),
            lambda: ct.volume_m3(0, 1, 1),
            lambda: ct.sum_donations([("A", -1)]),
            lambda: ct.assign_duty(["A", "A"], 2, seed=0),
            lambda: ct.assign_duty([], 2, seed=0),
            lambda: ct.assign_duty(["A"], 0, seed=0),
        ]
        for call in bad_calls:
            with self.assertRaises(ValueError):
                call()


if __name__ == "__main__":
    unittest.main()
