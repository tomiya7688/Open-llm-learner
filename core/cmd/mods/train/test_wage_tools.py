# 時給・残業代の計算（U2319）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"残業代の内訳・円未満の切り捨て・0 時間・割増率の範囲・月給からの時給を確かめる"},
#  "処理":["overtime_pay の通常分・割増分・合計を確かめる","overtime_pay の円未満切り捨て（ROUND_DOWN）を確かめる","overtime_pay の 0 時間と 0％ を確かめる","overtime_pay の割増率の範囲外と負の値の ValueError を確かめる","overtime_pay の表示文の注意書きを確かめる","hourly_from_monthly の切り捨てと既知の値を確かめる","hourly_from_monthly の所定時間 0 と負の値の ValueError を確かめる","不正な型（bool・文字・nan）の ValueError を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest

import wage_tools as wt


# {"責務":{"WageToolsTest":"wage_tools の残業代の内訳・時給の算出・検査を確かめる unittest の試験群"}}
class WageToolsTest(unittest.TestCase):

    # {"責務":{"test_overtime_pay_basic_breakdown":"時給 1000 円・10 時間・割増率 25％ の内訳と合計が正しいことを確かめる"}}
    def test_overtime_pay_basic_breakdown(self):
        r = wt.overtime_pay(1000, 10, 25)
        self.assertEqual(r["base"], 10000)
        self.assertEqual(r["premium"], 2500)
        self.assertEqual(r["total"], 12500)

    # {"責務":{"test_overtime_pay_fractional_hours":"端数の時間を含む場合の割増分が正しいことを確かめる"}}
    def test_overtime_pay_fractional_hours(self):
        r = wt.overtime_pay(1200, "1.5", 125)
        # 通常分 1800、割増分 1200 × 1.25 × 1.5 = 2250
        self.assertEqual(r["base"], 1800)
        self.assertEqual(r["premium"], 2250)
        self.assertEqual(r["total"], 4050)

    # {"責務":{"test_overtime_pay_rounds_down_to_yen":"円未満が切り捨てられ、合計が内訳の和と一致することを確かめる"}}
    def test_overtime_pay_rounds_down_to_yen(self):
        # 通常分 1001 × 0.5 = 500.5 は 500 に切り捨てる
        r = wt.overtime_pay(1001, "0.5", 25)
        self.assertEqual(r["base"], 500)
        # 割増分 1001 × 25 ÷ 100 × 0.5 = 125.125 → 125
        self.assertEqual(r["premium"], 125)
        self.assertEqual(r["total"], r["base"] + r["premium"])

    # {"責務":{"test_overtime_pay_zero_hours":"0 時間の時は全ての金額が 0 になることを確かめる"}}
    def test_overtime_pay_zero_hours(self):
        r = wt.overtime_pay(1000, 0, 50)
        self.assertEqual((r["base"], r["premium"], r["total"]), (0, 0, 0))

    # {"責務":{"test_overtime_pay_zero_premium":"割増率 0％ の時は割増分が 0 で合計が通常分と同じになることを確かめる"}}
    def test_overtime_pay_zero_premium(self):
        r = wt.overtime_pay(1000, 3, 0)
        self.assertEqual((r["base"], r["premium"], r["total"]), (3000, 0, 3000))

    # {"責務":{"test_overtime_pay_premium_upper_bound":"割増率 200％ が受け付けられ、201 は ValueError になることを確かめる"}}
    def test_overtime_pay_premium_upper_bound(self):
        r = wt.overtime_pay(100, 1, 200)
        self.assertEqual(r["premium"], 200)
        with self.assertRaises(ValueError):
            wt.overtime_pay(100, 1, 201)

    # {"責務":{"test_overtime_pay_invalid_inputs":"負の時給・時間・割増率と bool・nan の ValueError を確かめる"}}
    def test_overtime_pay_invalid_inputs(self):
        with self.assertRaises(ValueError):
            wt.overtime_pay(-1, 1, 25)
        with self.assertRaises(ValueError):
            wt.overtime_pay(1000, -0.5, 25)
        with self.assertRaises(ValueError):
            wt.overtime_pay(1000, 1, -1)
        with self.assertRaises(ValueError):
            wt.overtime_pay(True, 1, 25)
        with self.assertRaises(ValueError):
            wt.overtime_pay(1000, float("nan"), 25)

    # {"責務":{"test_overtime_pay_display_notice":"表示文に利用者入力の注意書きが含まれることを確かめる"}}
    def test_overtime_pay_display_notice(self):
        r = wt.overtime_pay(1000, 2, 25)
        self.assertIn("法定の割増率は利用者の入力値を使っています。最新の基準は労働基準の案内で確認してください", r["display"])
        self.assertIn("合計 2500 円", r["display"])

    # {"責務":{"test_hourly_from_monthly_known_values":"月給と所定時間から時給が正しく求まることを確かめる"}}
    def test_hourly_from_monthly_known_values(self):
        self.assertEqual(wt.hourly_from_monthly(200000, 160), 1250)
        self.assertEqual(wt.hourly_from_monthly(0, 160), 0)

    # {"責務":{"test_hourly_from_monthly_rounds_down":"割り切れない時に円未満が切り捨てられることを確かめる"}}
    def test_hourly_from_monthly_rounds_down(self):
        # 200000 ÷ 150 = 1333.33... → 1333
        self.assertEqual(wt.hourly_from_monthly(200000, 150), 1333)

    # {"責務":{"test_hourly_from_monthly_invalid_inputs":"所定時間 0・負の値・不正な型が ValueError になることを確かめる"}}
    def test_hourly_from_monthly_invalid_inputs(self):
        with self.assertRaises(ValueError):
            wt.hourly_from_monthly(200000, 0)
        with self.assertRaises(ValueError):
            wt.hourly_from_monthly(-1, 160)
        with self.assertRaises(ValueError):
            wt.hourly_from_monthly(200000, -160)
        with self.assertRaises(ValueError):
            wt.hourly_from_monthly("abc", 160)


if __name__ == "__main__":
    unittest.main()
