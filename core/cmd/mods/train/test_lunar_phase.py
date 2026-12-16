# lunar_phase（U5011）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"月齢の計算、月の形の区分、日付の検査を試験する"}}
import unittest

from lunar_phase import lunar_phase


class LunarPhaseTest(unittest.TestCase):
    # {"責務":{"LunarPhaseTest":"lunar_phase の計算結果と拒否する入力を試験する"}}

    # 試験名: 基準の新月の翌日は月齢が小さく、新月の形になる
    def test_day_after_reference_is_new_moon(self):
        # 2000-01-07 は基準の新月の約 0.2 日後
        result = lunar_phase("2000-01-07")
        self.assertEqual(result, {"月齢": 0.2, "月の形": "新月"})

    # 試験名: 基準の新月から約 14.8 日後は満月になる
    def test_full_moon_name(self):
        # 2000-01-21 は月齢 14.2 で、満月の区分に入る
        result = lunar_phase("2000-01-21")
        self.assertEqual(result, {"月齢": 14.2, "月の形": "満月"})

    # 試験名: 朔望月を一周した日は、同じ形に戻る
    def test_wraps_after_one_synodic_month(self):
        # 30 日後は朔望月の余りで 29.2 になり、新月の区分に戻る
        result = lunar_phase("2000-02-05")
        self.assertEqual(result, {"月齢": 29.2, "月の形": "新月"})

    # 試験名: 一日進むと月齢は約一日増える（朔望月の範囲内）
    def test_age_increases_by_one_day(self):
        today = lunar_phase("2026-12-16")["月齢"]
        tomorrow = lunar_phase("2026-12-17")["月齢"]
        diff = (tomorrow - today) % 29.530588853
        self.assertAlmostEqual(diff, 1.0, delta=0.1)

    # 試験名: 結果の月齢は小数第一位で、朔望月未満の数である
    def test_output_has_one_decimal_and_range(self):
        result = lunar_phase("2026-12-16")
        self.assertEqual(round(result["月齢"], 1), result["月齢"])
        self.assertTrue(0 <= result["月齢"] < 29.530588853)
        self.assertIn(result["月の形"], [
            "新月", "三日月", "上弦の月", "十日余りの月",
            "満月", "十六夜の月", "下弦の月", "二十日余りの月",
        ])

    # 試験名: 日付の形式が違う時は拒否する
    def test_rejects_bad_format(self):
        for bad in ["2000/01/07", "2000-1-7", "20000107", "2000-01-07T00:00"]:
            with self.assertRaises(ValueError):
                lunar_phase(bad)

    # 試験名: 存在しない日付は拒否する
    def test_rejects_nonexistent_date(self):
        with self.assertRaises(ValueError):
            lunar_phase("2001-02-29")

    # 試験名: 範囲外の年と、文字列でない入力は拒否する
    def test_rejects_out_of_range_year_and_non_string(self):
        with self.assertRaises(ValueError):
            lunar_phase("1899-12-31")
        with self.assertRaises(ValueError):
            lunar_phase("2101-01-01")
        with self.assertRaises(ValueError):
            lunar_phase(20000107)


if __name__ == "__main__":
    unittest.main()
