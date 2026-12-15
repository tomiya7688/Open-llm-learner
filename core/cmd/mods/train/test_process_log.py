#!/usr/bin/env python3
# 工程ごとの時間の表（process_log）の試験: 工程の順と合計、時間と分への換算、割合の丸め、不正な入力の拒否。
# {"責務":{"ProcessLogTest":"process_table が設計どおりの表・合計・割合を返し、不正な入力を拒否することを確かめる"},
#  "処理":["工程の順と同名工程の合計を確かめる","時間と分への換算を確かめる","割合の小数第1位への丸めを確かめる","不正な入力の拒否を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import process_log  # noqa: E402


# {"責務":{"ProcessLogTest":"工程ごとの時間の表の試験"},"処理":["表・合計・割合を確かめる","不正な入力の拒否を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
class ProcessLogTest(unittest.TestCase):
    def test_order_is_first_appearance_and_same_names_are_summed(self):
        # {"責務":{"test_order_is_first_appearance_and_same_names_are_summed":"工程の順が最初の出現順で、同名の時間が合計されることを確かめる"},"処理":["同名の工程を散らして渡す","最初の出現順の並びと合計を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        res = process_log.process_table([("切断", 10), ("溶接", 20), ("切断", 5)])
        self.assertEqual([r["name"] for r in res["table"]], ["切断", "溶接"])
        self.assertEqual(res["table"][0]["minutes"], 15)
        self.assertEqual(res["total_minutes"], 35)

    def test_total_is_split_into_hours_and_minutes(self):
        # {"責務":{"test_total_is_split_into_hours_and_minutes":"合計時間を時間と分に分けることを確かめる"},"処理":["合計が 135 分になる入力を渡す","2 時間 15 分になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        res = process_log.process_table([("a", 50), ("b", 75), ("c", 10)])
        self.assertEqual(res["total"], {"hours": 2, "minutes": 15})

    def test_total_of_exact_hour(self):
        # {"責務":{"test_total_of_exact_hour":"合計がちょうど 60 分の時、1 時間 0 分になることを確かめる"},"処理":["合計 60 分を渡す","1 時間 0 分になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        res = process_log.process_table([("a", 60)])
        self.assertEqual(res["total"], {"hours": 1, "minutes": 0})

    def test_share_is_rounded_to_one_decimal(self):
        # {"責務":{"test_share_is_rounded_to_one_decimal":"割合が小数第1位に丸められることを確かめる"},"処理":["1 対 2 の時間を渡す","33.3 と 66.7 になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        res = process_log.process_table([("a", 1), ("b", 2)])
        self.assertEqual([r["share"] for r in res["table"]], [33.3, 66.7])

    def test_share_half_rounds_up(self):
        # {"責務":{"test_share_half_rounds_up":"割合の境界値 0.25 と 99.75 を上へ丸めることを確かめる"},"処理":["1 分と 399 分を渡す","0.3 と 99.8 になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        res = process_log.process_table([("a", 1), ("b", 399)])
        self.assertEqual([r["share"] for r in res["table"]], [0.3, 99.8])

    def test_single_step_is_one_hundred_percent(self):
        # {"責務":{"test_single_step_is_one_hundred_percent":"工程が一つの時、割合が 100.0 になることを確かめる"},"処理":["工程を一つ渡す","割合が 100.0 であることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        res = process_log.process_table([("a", 7)])
        self.assertEqual(res["table"][0]["share"], 100.0)

    def test_empty_rows_are_rejected(self):
        # {"責務":{"test_empty_rows_are_rejected":"空の列を ValueError にすることを確かめる"},"処理":["空の list を渡す","ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            process_log.process_table([])

    def test_minutes_must_be_positive(self):
        # {"責務":{"test_minutes_must_be_positive":"所要時間が 0 以下の時に ValueError にすることを確かめる"},"処理":["0 分と負の分を渡す","どちらも ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            process_log.process_table([("a", 0)])
        with self.assertRaises(ValueError):
            process_log.process_table([("a", -3)])

    def test_minutes_must_be_int(self):
        # {"責務":{"test_minutes_must_be_int":"小数・文字列・bool の所要時間を TypeError にすることを確かめる"},"処理":["小数・文字列・bool を渡す","どれも TypeError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        for bad in (1.5, "5", True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    process_log.process_table([("a", bad)])

    def test_name_must_be_non_empty_str(self):
        # {"責務":{"test_name_must_be_non_empty_str":"工程名が空や文字列以外の時に拒否することを確かめる"},"処理":["空の工程名を渡す","数の工程名を渡す","それぞれ ValueError と TypeError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            process_log.process_table([("", 5)])
        with self.assertRaises(TypeError):
            process_log.process_table([(12, 5)])

    def test_row_shape_is_checked(self):
        # {"責務":{"test_row_shape_is_checked":"2 要素でない行を ValueError にすることを確かめる"},"処理":["3 要素の行を渡す","ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            process_log.process_table([("a", 5, "x")])

    def test_input_is_not_mutated(self):
        # {"責務":{"test_input_is_not_mutated":"入力の列と組が書き換わらないことを確かめる"},"処理":["入力を渡す","元の入力と一致することを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        rows = [("a", 5), ("b", 6), ("a", 7)]
        before = [tuple(r) for r in rows]
        process_log.process_table(rows)
        self.assertEqual([tuple(r) for r in rows], before)


if __name__ == "__main__":
    unittest.main()
