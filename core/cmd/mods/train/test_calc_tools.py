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

    # {"責務":{"test_zero_boundary":"0 の入力が 0 の結果になり、0 にできない値は拒否されることを確かめる"},
    #  "処理":["0 円の割り勘・税・割引・原価・年金・保険料・収支が 0 か 0 に近い結果になるか確かめる","0 人・0 本など数量の 0 が拒否されるか確かめる","0 の割引率と 0 の原価で境界の結果が正しいか確かめる"]}
    def test_zero_boundary(self):
        r = ct.split_bill(0, 3)
        self.assertEqual((r["一人分"], r["差額"]), (0, 0))
        self.assertEqual(ct.tax_included(0, 0.1)["税込"], 0)
        self.assertEqual(ct.tax_excluded(0, 0.1)["税抜"], 0)
        self.assertEqual(ct.discount_price(0, 0.5)["割引後"], 0)
        # 割引率 0 は値を変えない
        self.assertEqual(ct.discount_price(500, 0)["割引後"], 500)
        self.assertEqual(ct.margin_info(0, 100)["利益率"], 1)
        self.assertEqual(ct.price_for_margin(0, 0.3), 0)
        self.assertEqual(ct.household_balance({}, {})["収支"], 0)
        self.assertEqual(ct.pension_total(0, 12)["総額"], 0)
        self.assertEqual(ct.pension_total(65000, 0)["総額"], 0)
        self.assertEqual(ct.social_insurance(0, [("健康保険", 0.1)])["差引"], 0)
        self.assertEqual(ct.convert_unit(0, "g", "kg", {"g": 1, "kg": 1000}), 0)
        self.assertEqual(ct.road_value(0, 10)["評価額"], 0)
        self.assertEqual(ct.sum_donations([])["合計"], 0)
        self.assertEqual(ct.sum_donations([("A", 0)])["人別"], {"A": 0})
        # 0 の人数・本数・面積は拒否する
        for call in [lambda: ct.split_bill(100, 0),
                     lambda: ct.volume_m3(100, 100, 3000, 0),
                     lambda: ct.road_value(100, 0),
                     lambda: ct.assign_duty(["A"], 0, seed=0)]:
            with self.assertRaises(ValueError):
                call()

    # {"責務":{"test_negative_refused_extra":"負の金額・率・面積が ValueError で拒否されることを確かめる"},
    #  "処理":["負の金額と負の率を、税・割引・原価・年金・所得税・換算・材積などに渡す","負の単位や負の寄付額が拒否されることを確かめる"]}
    def test_negative_refused_extra(self):
        bad_calls = [
            lambda: ct.split_bill(10, 2, "四捨五入", -1),
            lambda: ct.tax_included(-100, 0.1),
            lambda: ct.tax_included(100, -0.1),
            lambda: ct.tax_excluded(-100, 0.1),
            lambda: ct.discount_price(-1, 0.1),
            lambda: ct.discount_price(100, -0.1),
            lambda: ct.margin_info(-1, 100),
            lambda: ct.margin_info(100, -1),
            lambda: ct.price_for_margin(-1, 0.1),
            lambda: ct.price_for_margin(100, -0.1),
            lambda: ct.pension_total(-1, 12),
            lambda: ct.pension_total(1, -1),
            lambda: ct.household_balance({"給料": -1}, {}),
            lambda: ct.income_tax(-1, [(None, 0.1, 0)]),
            lambda: ct.convert_currency(-1, 0.5),
            lambda: ct.convert_currency(1, -0.5),
            lambda: ct.road_value(-1, 10),
            lambda: ct.volume_m3(-1, 1, 1),
            lambda: ct.tax_included(100, 0.1, "四捨五入", -10),
        ]
        for call in bad_calls:
            with self.assertRaises(ValueError):
                call()

    # {"責務":{"test_very_large_values":"非常に大きい金額でも桁を落とさず、正しい結果になることを確かめる"},
    #  "処理":["10 の 15 乗を 3 人で割る割り勘の端数と差額を確かめる","10 の 12 乗の税込・10 の 18 乗の割引・10 の 12 乗 × 1000 回の年金を確かめる","大きな有効数字と材積の結果が指数表記にならないか確かめる"]}
    def test_very_large_values(self):
        r = ct.split_bill(10 ** 15, 3)
        self.assertEqual((r["一人分"], r["差額"]), (333333333333333, 1))
        self.assertEqual(ct.tax_included(10 ** 12, 0.1)["税込"], 1100000000000)
        self.assertEqual(ct.discount_price(10 ** 18, 0.5)["割引後"], 5 * 10 ** 17)
        self.assertEqual(ct.pension_total(10 ** 12, 1000)["総額"], 10 ** 15)
        self.assertEqual(ct.significant_figures(1234567890123, 3), "1230000000000")
        self.assertEqual(ct.convert_currency(10 ** 20, 1.5, 0)["換算後"], 15 * 10 ** 19)
        v = ct.volume_m3(10 ** 4, 10 ** 4, 10 ** 4)["材積m3"]
        self.assertEqual(v, 1000)
        self.assertEqual(ct.volume_m3(10 ** 4, 10 ** 4, 10 ** 4)["表示"], "1000 m3")

    # {"責務":{"test_decimal_round_half_up":"小数の端数が ROUND_HALF_UP（四捨五入）と切り捨て・切り上げどおりに丸まることを確かめる"},
    #  "処理":["割り勘の 2.5 円を 四捨五入・切り捨てで丸める","税込の 0.5 円、換算の 0.125 を桁数 2 で丸める","float の 0.1 を repr 経由で Decimal にし、二進の誤差が入らないことを確かめる"]}
    def test_decimal_round_half_up(self):
        r = ct.split_bill(5, 2, "四捨五入")
        self.assertEqual((r["一人分"], r["差額"]), (3, -1))
        self.assertEqual(ct.split_bill(5, 2, "切り捨て")["一人分"], 2)
        self.assertEqual(ct.tax_included(0.5, 0)["税込"], 1)
        self.assertEqual(ct.tax_included(0.4, 0)["税込"], 0)
        self.assertEqual(ct.convert_currency(0.125, 1, 2)["換算後"], Decimal("0.13"))
        self.assertEqual(ct.convert_currency(1, 0.125, 2)["換算後"], Decimal("0.13"))
        self.assertEqual(ct.convert_currency(1, 0.125, 2, "切り捨て")["換算後"], Decimal("0.12"))
        # float の 0.1 は二進の誤差を入れず、0.1 として扱われる
        self.assertEqual(ct.tax_included(0.1, 0.2, "四捨五入", 0.1)["税込"], Decimal("0.1"))
        self.assertEqual(ct.margin_info(3, 7)["表示"], "57.1%")
        self.assertEqual(ct.road_value(10, 1.5, 1.5, "四捨五入")["評価額"], 23)
        self.assertEqual(ct.road_value(10, 1.5, 1.5)["評価額"], 22)
        self.assertEqual(ct.significant_figures(0.25, 1), "0.3")
        self.assertEqual(ct.significant_figures(0.0005, 1), "0.0005")
        self.assertEqual(ct.volume_m3(1, 1, 1)["材積m3"], Decimal("0.000000001"))

    # {"責務":{"test_tax_and_unit_round_trip":"税込と税抜、換算先と換算元が往復で元の値に戻ることを確かめる"},
    #  "処理":["税抜から税込、税込から税抜へ戻して元の価格に一致するか確かめる","分量を単位の係数で換算し、逆の単位で戻して元の値に一致するか確かめる"]}
    def test_tax_and_unit_round_trip(self):
        for price in [0, 1, 999, 1000, 12345]:
            for rate in [0, 0.05, 0.08, 0.1]:
                with self.subTest(price=price, rate=rate):
                    incl = ct.tax_included(price, rate)["税込"]
                    self.assertEqual(ct.tax_excluded(incl, rate)["税抜"], price)
        table = {"g": 1, "kg": 1000, "mg": Decimal("0.001")}
        for value in [0, 1, 2.5, 1234]:
            for a, b in [("g", "kg"), ("kg", "mg"), ("mg", "g")]:
                with self.subTest(value=value, a=a, b=b):
                    there = ct.convert_unit(value, a, b, table)
                    self.assertEqual(ct.convert_unit(there, b, a, table), Decimal(str(value)))


if __name__ == "__main__":
    unittest.main()
