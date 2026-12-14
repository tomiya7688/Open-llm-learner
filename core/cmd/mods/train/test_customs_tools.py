# 関税の計算の確認（U2305）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"関税・合計・消費税の確認額の結果と、不正な入力の拒否を確かめる"},
#  "処理":["関税額・合計・表示文の結果を確かめる","円未満の切り捨てを確かめる","消費税の確認額を確かめる","範囲外・負・数でない入力が ValueError になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest
from decimal import Decimal

import customs_tools as ct


# {"責務":{"CustomsToolsTest":"customs_tools の関数の結果と拒否の動作を検査する unittest の試験群"}}
class CustomsToolsTest(unittest.TestCase):

    # {"責務":{"test_duty_basic":"課税価格と税率から関税額と合計が正しく求まることを確かめる"}}
    def test_duty_basic(self):
        r = ct.customs_duty(100000, 10)
        self.assertEqual(r["duty"], Decimal("10000"))
        self.assertEqual(r["total"], Decimal("110000"))

    # {"責務":{"test_duty_round_down":"関税額が円未満を切り捨てられることを確かめる"}}
    def test_duty_round_down(self):
        # 12345 × 3.5% = 432.075 なので 432 円（切り捨て）
        r = ct.customs_duty(12345, "3.5")
        self.assertEqual(r["duty"], Decimal("432"))
        self.assertEqual(r["total"], Decimal("12777"))

    # {"責務":{"test_duty_zero_and_full_rate":"税率 0％ と 100％ の境界が正しく計算されることを確かめる"}}
    def test_duty_zero_and_full_rate(self):
        r = ct.customs_duty(50000, 0)
        self.assertEqual((r["duty"], r["total"]), (Decimal("0"), Decimal("50000")))
        r = ct.customs_duty(50000, 100)
        self.assertEqual((r["duty"], r["total"]), (Decimal("50000"), Decimal("100000")))

    # {"責務":{"test_duty_float_no_error":"float の税率が二進の誤差なしに扱われることを確かめる"}}
    def test_duty_float_no_error(self):
        # 1000000 × 0.1% = 1000 円を誤差なしに得る
        r = ct.customs_duty(1000000, 0.1)
        self.assertEqual(r["duty"], Decimal("1000"))

    # {"責務":{"test_duty_display":"表示文に課税価格・税率・関税・合計と円未満の注記が入ることを確かめる"}}
    def test_duty_display(self):
        r = ct.customs_duty(100000, 10)
        self.assertIn("100,000", r["display"])
        self.assertIn("税率 10％", r["display"])
        self.assertIn("円未満切り捨て", r["display"])
        self.assertIn("110,000", r["display"])
        # 表示文は1行である
        self.assertNotIn("\n", r["display"])

    # {"責務":{"test_consumption_tax_basic":"税込み課税価格に対する消費税の確認額が求まることを確かめる"}}
    def test_consumption_tax_basic(self):
        # （100000 + 10000）× 10% = 11000
        self.assertEqual(ct.consumption_tax_on_total(100000, 10000, 10), Decimal("11000"))

    # {"責務":{"test_consumption_tax_round_down":"消費税の確認額が円未満を切り捨てられることを確かめる"}}
    def test_consumption_tax_round_down(self):
        # 1001 × 10% = 100.1 なので 100
        self.assertEqual(ct.consumption_tax_on_total(1001, 0, 10), Decimal("100"))

    # {"責務":{"test_string_input_accepted":"文字列の数も受け付けることを確かめる"}}
    def test_string_input_accepted(self):
        r = ct.customs_duty("5000", "20")
        self.assertEqual((r["duty"], r["total"]), (Decimal("1000"), Decimal("6000")))

    # {"責務":{"test_negative_value_rejected":"負の課税価格・関税額を両方の関数が拒否することを確かめる"}}
    def test_negative_value_rejected(self):
        with self.assertRaises(ValueError):
            ct.customs_duty(-1, 10)
        with self.assertRaises(ValueError):
            ct.consumption_tax_on_total(-1, 0, 10)
        with self.assertRaises(ValueError):
            ct.consumption_tax_on_total(100, -1, 10)

    # {"責務":{"test_rate_out_of_range_rejected":"税率が 0 未満・100 超の場合に拒否されることを確かめる"}}
    def test_rate_out_of_range_rejected(self):
        with self.assertRaises(ValueError):
            ct.customs_duty(1000, 100.01)
        with self.assertRaises(ValueError):
            ct.customs_duty(1000, -0.5)
        with self.assertRaises(ValueError):
            ct.consumption_tax_on_total(1000, 0, 101)

    # {"責務":{"test_invalid_input_rejected":"bool・文字・nan・inf の入力が拒否されることを確かめる"}}
    def test_invalid_input_rejected(self):
        with self.assertRaises(ValueError):
            ct.customs_duty(True, 10)
        with self.assertRaises(ValueError):
            ct.customs_duty("abc", 10)
        with self.assertRaises(ValueError):
            ct.customs_duty(1000, float("nan"))
        with self.assertRaises(ValueError):
            ct.consumption_tax_on_total(float("inf"), 0, 10)


if __name__ == "__main__":
    unittest.main()
