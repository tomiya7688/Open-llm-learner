# weather_tools の換算・集計・入力拒否を検証する単体試験（標準ライブラリの unittest）。
# 作者: Tomiya
import math
import unittest

from weather_tools import summarize_daily, to_celsius, to_fahrenheit


# {
#   "責務": { "WeatherConversionTest": "摂氏と華氏の換算と小数第1位の丸めを検証する" },
#   "処理": ["既知の換算値を確認する", "往復換算で値が戻るかを確認する", "ROUND_HALF_UP の丸めを確認する"]
# }
class WeatherConversionTest(unittest.TestCase):

    # {
    #   "責務": { "test_known_conversions": "代表的な換算値が正しいことを確認する" },
    #   "処理": ["20℃、98.6℉、212℉、-40℉ の換算を確認する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_known_conversions(self):
        # 体温・沸点・氷点下の代表値を確認する
        self.assertEqual(to_fahrenheit(20), 68.0)
        self.assertEqual(to_celsius(98.6), 37.0)
        self.assertEqual(to_celsius(212), 100.0)
        self.assertEqual(to_fahrenheit(-40), -40.0)

    # {
    #   "責務": { "test_round_trip": "摂氏→華氏→摂氏の往復で元の値に戻ることを確認する" },
    #   "処理": ["複数の摂氏値で往復換算し、小数第1位の値と一致するか確認する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_round_trip(self):
        # 小数第1位までの値は往復しても同じ値に戻る
        for c in [-40, 0, 20, 36.6, 100]:
            with self.subTest(c=c):
                self.assertEqual(to_celsius(to_fahrenheit(c)), float(c))

    # {
    #   "責務": { "test_round_half_up": "小数第1位の五分が絶対値の大きい方へ丸められることを確認する" },
    #   "処理": ["正の0.25、負の-0.25、華氏の1.25を確認する", "割り切れない値の丸めを確認する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_round_half_up(self):
        # 銀行丸めなら 0.2 になる箇所が 0.3 になることを確認する
        self.assertEqual(to_celsius(32.45), 0.3)
        # 負の側も絶対値が大きい方へ丸める
        self.assertEqual(to_celsius(31.55), -0.3)
        self.assertEqual(to_fahrenheit(1.25), 34.3)
        # 割り切れない値は通常の四捨五入になる
        self.assertEqual(to_celsius(100), 37.8)


# {
#   "責務": { "SummarizeDailyTest": "日次の集計結果、猛暑日数、入力の拒否を検証する" },
#   "処理": ["集計値と表示文を確認する", "同値や入力順の扱いを確認する", "不正入力の拒否を確認する"]
# }
class SummarizeDailyTest(unittest.TestCase):

    # {
    #   "責務": { "test_basic_summary": "基本的な集計値（日数・最高・最低・平均・表示）を確認する" },
    #   "処理": ["3日分を集計し、各項目の値を確認する", "平均が各日の平均の平均になることを確認する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_basic_summary(self):
        records = [
            {"date": "2024-07-01", "min_c": 20.0, "max_c": 30.0},
            {"date": "2024-07-02", "min_c": 22.0, "max_c": 34.0},
            {"date": "2024-07-03", "min_c": 18.0, "max_c": 26.0},
        ]
        result = summarize_daily(records, 30)
        self.assertEqual(result["days"], 3)
        self.assertEqual(result["highest"], {"date": "2024-07-02", "temp_c": 34.0})
        self.assertEqual(result["lowest"], {"date": "2024-07-03", "temp_c": 18.0})
        # 日平均は 25, 28, 22 → 平均 25.0
        self.assertEqual(result["mean"], 25.0)
        # 最高 30.0（閾値ちょうど）と 34.0 の2日が猛暑日
        self.assertEqual(result["hot_days"], 2)
        self.assertIn("3日間", result["display"])
        self.assertIn("2024-07-02", result["display"])

    # {
    #   "責務": { "test_mean_uses_daily_midpoint": "日平均が (min+max)/2 の平均で、小数第1位に丸められることを確認する" },
    #   "処理": ["日平均が 1.5 と 2.0 になる2日分を集計する", "平均 1.75 が ROUND_HALF_UP で 1.8 になることを確認する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_mean_uses_daily_midpoint(self):
        records = [
            {"date": "2024-01-01", "min_c": 1, "max_c": 2},
            {"date": "2024-01-02", "min_c": 2, "max_c": 2},
        ]
        result = summarize_daily(records, 10)
        # (1.5 + 2.0) / 2 = 1.75 → 1.8
        self.assertEqual(result["mean"], 1.8)

    # {
    #   "責務": { "test_keeps_input_order_and_first_on_tie": "日付順に並べず入力順で処理し、同値の最高・最低は先頭の日を選ぶことを確認する" },
    #   "処理": ["日付を逆順にした入力で集計する", "最高が同値の2日のうち先頭を選ぶことを確認する", "days が入力件数と一致することを確認する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_keeps_input_order_and_first_on_tie(self):
        records = [
            {"date": "2024-08-10", "min_c": 10.0, "max_c": 30.0},
            {"date": "2024-08-01", "min_c": 5.0, "max_c": 30.0},
            {"date": "2024-08-05", "min_c": 5.0, "max_c": 28.0},
        ]
        result = summarize_daily(records, 35)
        self.assertEqual(result["days"], 3)
        # 最高 30.0 の同値は入力の先頭（2024-08-10）を採用する
        self.assertEqual(result["highest"]["date"], "2024-08-10")
        # 最低 5.0 の同値は入力の先頭（2024-08-01）を採用する
        self.assertEqual(result["lowest"]["date"], "2024-08-01")

    # {
    #   "責務": { "test_hot_days_threshold_is_inclusive": "猛暑日の判定が閾値ちょうどを含み、未満を含まないことを確認する" },
    #   "処理": ["最高30.0、29.9、35.0の3日を閾値30で集計する", "30.0 と 35.0 の2日が数えられることを確認する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_hot_days_threshold_is_inclusive(self):
        records = [
            {"date": "2024-06-01", "min_c": 20.0, "max_c": 30.0},
            {"date": "2024-06-02", "min_c": 20.0, "max_c": 29.9},
            {"date": "2024-06-03", "min_c": 20.0, "max_c": 35.0},
        ]
        result = summarize_daily(records, 30)
        self.assertEqual(result["hot_days"], 2)

    # {
    #   "責務": { "test_accepts_single_record": "1件だけの入力でも全項目が1日分の値になることを確認する" },
    #   "処理": ["1件を集計し、最高・最低・平均が同じ日の値になることを確認する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_accepts_single_record(self):
        result = summarize_daily([{"date": "2024-02-29", "min_c": 4, "max_c": 12}], 40)
        self.assertEqual(result["days"], 1)
        self.assertEqual(result["mean"], 8.0)
        self.assertEqual(result["hot_days"], 0)

    # {
    #   "責務": { "test_rejects_invalid_date": "日付の形式が違う、または実在しない場合に ValueError になることを確認する" },
    #   "処理": ["区切り文字・桁数の誤り、存在しない日付を順に与える", "いずれも ValueError になることを確認する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_rejects_invalid_date(self):
        for bad in ["2024/01/01", "2024-1-1", "2024-02-30", "20240101", ""]:
            with self.subTest(date=bad):
                with self.assertRaises(ValueError):
                    summarize_daily([{"date": bad, "min_c": 1, "max_c": 2}], 30)

    # {
    #   "責務": { "test_rejects_min_greater_than_max": "最低気温が最高気温を超える行を ValueError で拒否することを確認する" },
    #   "処理": ["min_c > max_c の1件を与える", "ValueError になることを確認する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_rejects_min_greater_than_max(self):
        with self.assertRaises(ValueError):
            summarize_daily([{"date": "2024-03-01", "min_c": 12, "max_c": 10}], 30)

    # {
    #   "責務": { "test_rejects_non_numeric_values": "数値でない値、bool、NaN、無限大を ValueError で拒否することを確認する" },
    #   "処理": ["文字列・None・bool・NaN・無限大を順に与える", "いずれも ValueError になることを確認する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_rejects_non_numeric_values(self):
        bad_values = ["12", None, True, math.nan, math.inf]
        for bad in bad_values:
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    summarize_daily([{"date": "2024-03-01", "min_c": bad, "max_c": 20}], 30)
        with self.assertRaises(ValueError):
            to_celsius("68")

    # {
    #   "責務": { "test_rejects_empty_or_missing_keys": "空のリスト、欠けた項目、辞書以外の行を ValueError で拒否することを確認する" },
    #   "処理": ["空のリストを与える", "date の欠けた行と辞書でない行を与える", "いずれも ValueError になることを確認する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_rejects_empty_or_missing_keys(self):
        with self.assertRaises(ValueError):
            summarize_daily([], 30)
        with self.assertRaises(ValueError):
            summarize_daily([{"min_c": 1, "max_c": 2}], 30)
        with self.assertRaises(ValueError):
            summarize_daily(["2024-01-01"], 30)


if __name__ == "__main__":
    unittest.main()
