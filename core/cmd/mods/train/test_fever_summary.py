# fever_summary（U5317）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"平均の計算、発熱回数、範囲外や空の一覧の拒否、結果の表示を試験する"}}
import unittest

from fever_summary import fever_summary


class FeverSummaryTest(unittest.TestCase):
    # {"責務":{"FeverSummaryTest":"fever_summary の計算結果と拒否する入力を試験する"}}

    # 試験名: 代表的な値で平均を小数第一位に丸め、発熱回数を数える
    def test_typical_average_and_fever_count(self):
        # 合計 36.5+37.5+38.0 = 112.0、平均 37.333… → 37.3、37.5 以上は 2 回
        result = fever_summary([36.5, 37.5, 38.0])
        self.assertEqual(result["平均"], 37.3)
        self.assertEqual(result["発熱回数"], 2)
        # 37.4 は発熱に入らない（境界の確認）
        self.assertEqual(fever_summary([37.4])["発熱回数"], 0)

    # 試験名: 負の値や範囲外、空の一覧は ValueError
    def test_rejects_out_of_range_and_empty(self):
        with self.assertRaises(ValueError):
            fever_summary([])             # 空の一覧
        with self.assertRaises(ValueError):
            fever_summary([29.9])         # 下限より低い
        with self.assertRaises(ValueError):
            fever_summary([45.1])         # 上限より高い
        with self.assertRaises(ValueError):
            fever_summary([-36.5])        # 負の値
        with self.assertRaises(ValueError):
            fever_summary(["36.5"])       # 数値でない
        with self.assertRaises(ValueError):
            fever_summary([True])         # 真偽値は拒否

    # 試験名: 結果は平均（数値）と回数（整数）、表示は「度」「回」を含む
    def test_result_type_and_display(self):
        result = fever_summary([36.0, 38.0])
        self.assertIsInstance(result["平均"], float)
        self.assertIsInstance(result["発熱回数"], int)
        self.assertEqual(result["表示"], "平均 37.0 度、発熱 1 回")


if __name__ == "__main__":
    unittest.main()
