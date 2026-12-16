# pollen_days（U4515）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"飛散の日の割合の計算と拒否する入力を試験する"}}
import unittest

from pollen_days import pollen_day_ratio


class PollenDaysTest(unittest.TestCase):
    # {"責務":{"PollenDaysTest":"pollen_day_ratio の計算結果と拒否する入力を試験する"}}

    # 割合を百分率の整数で返す
    def test_returns_integer_percent(self):
        self.assertEqual(pollen_day_ratio([True, False, False, False]), 25)
        self.assertEqual(pollen_day_ratio([True, True, True]), 100)
        self.assertEqual(pollen_day_ratio([False, False]), 0)

    # 小数第一位以下は四捨五入し、0.5 は切り上げる
    def test_rounds_half_up(self):
        # 1/3 は 33.3 から 33、2/3 は 66.6 から 67
        self.assertEqual(pollen_day_ratio([True, False, False]), 33)
        self.assertEqual(pollen_day_ratio([True, True, False]), 67)
        # 1/8 は 12.5 から 13（切り上げ）
        self.assertEqual(pollen_day_ratio([True] + [False] * 7), 13)

    # 試験名: 空の一覧は拒否する
    def test_empty_list_raises(self):
        with self.assertRaises(ValueError):
            pollen_day_ratio([])

    # 真偽値でない値（1 や "yes" など）、一覧でない入力は拒否する
    def test_rejects_non_bool_values(self):
        for bad in ([1, 0], ["yes"], [None], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    pollen_day_ratio(bad)
