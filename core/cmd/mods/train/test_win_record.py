#!/usr/bin/env python3
# 勝敗の集計（U3601）の試験: 件数・勝率（引き分けを分母に含めない）・最長連勝・空の列・不正な入力。
# {"責務":{"WinRecordTest":"win_record.tally が設計どおりの集計と ValueError を返すことを確かめる"},
#  "処理":["件数と勝率を確かめる","引き分けの扱いと連勝の途切れを確かめる","空の列と全引き分けを確かめる","不正な語と列でない入力を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import win_record  # noqa: E402


class WinRecordTest(unittest.TestCase):
    # {"責務":{"WinRecordTest":"勝敗の集計の試験"},"処理":["件数・勝率・連勝・エラーを確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_counts_and_rate(self):
        # {"責務":{"test_counts_and_rate":"件数と勝率（小数第1位）を確かめる"},"処理":["3勝1敗の勝率が 75.0 になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        r = win_record.tally(["win", "loss", "win", "win"])
        self.assertEqual(r["games"], 4)
        self.assertEqual(r["wins"], 3)
        self.assertEqual(r["losses"], 1)
        self.assertEqual(r["draws"], 0)
        self.assertEqual(r["win_rate"], 75.0)

    def test_draw_excluded_from_denominator(self):
        # {"責務":{"test_draw_excluded_from_denominator":"引き分けが勝率の分母に入らないことを確かめる"},"処理":["1勝1敗1分の勝率が 50.0 になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        r = win_record.tally(["win", "draw", "loss"])
        self.assertEqual(r["draws"], 1)
        self.assertEqual(r["win_rate"], 50.0)

    def test_rate_rounds_to_one_decimal(self):
        # {"責務":{"test_rate_rounds_to_one_decimal":"勝率が小数第1位に四捨五入されることを確かめる"},"処理":["2勝1敗の 66.666… が 66.7 になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        r = win_record.tally(["win", "win", "loss"])
        self.assertEqual(r["win_rate"], 66.7)

    def test_longest_win_streak(self):
        # {"責務":{"test_longest_win_streak":"最長連勝を確かめ、負けと引き分けで連勝が途切れることを確かめる"},"処理":["連勝 3 が最長になることを確かめる","引き分けで途切れることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        r = win_record.tally(["win", "win", "loss", "win", "win", "win", "draw", "win"])
        self.assertEqual(r["longest_win_streak"], 3)

    def test_empty_list(self):
        # {"責務":{"test_empty_list":"空の列は件数 0、勝率 None、連勝 0 になることを確かめる"},"処理":["空の列の結果を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        r = win_record.tally([])
        self.assertEqual(r["games"], 0)
        self.assertIsNone(r["win_rate"])
        self.assertEqual(r["longest_win_streak"], 0)

    def test_only_draws_has_no_rate(self):
        # {"責務":{"test_only_draws_has_no_rate":"引き分けだけの列は勝率 None になることを確かめる"},"処理":["全引き分けの勝率が None であることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        r = win_record.tally(["draw", "draw"])
        self.assertEqual(r["games"], 2)
        self.assertIsNone(r["win_rate"])

    def test_unknown_word_raises(self):
        # {"責務":{"test_unknown_word_raises":"知らない語が ValueError になることを確かめる"},"処理":["大文字や別の語を拒否することを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        for bad in (["WIN"], ["win", "tie"], [None], [1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    win_record.tally(bad)

    def test_non_list_raises(self):
        # {"責務":{"test_non_list_raises":"列でない入力が ValueError になることを確かめる"},"処理":["文字列を拒否することを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            win_record.tally("win")


if __name__ == "__main__":
    unittest.main()
