# rice_polish（U4722）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"精米の歩合の計算と拒否する入力を試験する"}}
import unittest

from rice_polish import polish_ratio_percent


class RicePolishTest(unittest.TestCase):
    # {"責務":{"RicePolishTest":"polish_ratio_percent の計算結果と拒否する入力を試験する"}}

    # 試験名: 玄米と精米後の重さから、歩合（百分率）を小数第一位に丸めて返す
    def test_returns_ratio_rounded_to_one_decimal(self):
        # 六十 kg の玄米から五十四 kg なら 90.0％、三 kg から二 kg なら 66.666… を丸めて 66.7％
        self.assertEqual(polish_ratio_percent(60, 54), 90.0)
        self.assertEqual(polish_ratio_percent(3, 2), 66.7)
        self.assertEqual(polish_ratio_percent(1, 1), 100.0)
        self.assertEqual(polish_ratio_percent(1000, 0), 0.0)

    # 玄米が 0 以下、精米後が負の時は拒否する
    def test_rejects_non_positive_brown_or_negative_polished(self):
        with self.assertRaises(ValueError):
            polish_ratio_percent(0, 0)
        with self.assertRaises(ValueError):
            polish_ratio_percent(-60, 54)
        with self.assertRaises(ValueError):
            polish_ratio_percent(60, -1)

    # 精米後が玄米より重い時は、歩合が 100 を超えるので拒否する
    def test_rejects_polished_heavier_than_brown(self):
        with self.assertRaises(ValueError):
            polish_ratio_percent(60, 61)

    # 数値でない値は拒否する
    def test_rejects_non_numeric_values(self):
        with self.assertRaises(ValueError):
            polish_ratio_percent("60", 54)
        with self.assertRaises(ValueError):
            polish_ratio_percent(60, True)
