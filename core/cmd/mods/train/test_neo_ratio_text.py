# neo_ratio_text の試験。整数と小数の表記、0 以下・非有限・型違いの拒否を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_ratio_text import ratio_text


# {"責務":{"RatioTextTest":"ratio_text の整数・小数の表記、0 以下・非有限・型の違う入力を確かめる"},
#  "処理":["整数の値が小数点なしで書かれることを確かめる","小数が小数第 1 位に丸めて書かれることを確かめる","0 以下・NaN・無限大が ValueError になることを確かめる","bool・str が TypeError になることを確かめる"]}
class RatioTextTest(unittest.TestCase):
    # 正常: 整数の値（15.0）は小数点なしで「1:15」
    def test_integer_ratio_has_no_decimal(self):
        self.assertEqual(ratio_text(15.0), "1:15")
        self.assertEqual(ratio_text(15), "1:15")

    # 正常: 整数でない値は小数第 1 位まで（2.5 と 15.26 は 15.3）
    def test_fraction_ratio_has_one_decimal(self):
        self.assertEqual(ratio_text(2.5), "1:2.5")
        self.assertEqual(ratio_text(15.26), "1:15.3")

    # 拒否: 0 以下、NaN、無限大は ValueError
    def test_non_positive_or_non_finite_is_rejected(self):
        for ratio in (0.0, -1.0, float("nan"), float("inf")):
            with self.subTest(ratio=ratio):
                with self.assertRaises(ValueError):
                    ratio_text(ratio)

    # 拒否: bool と str は TypeError
    def test_wrong_type_is_rejected(self):
        with self.assertRaises(TypeError):
            ratio_text(True)
        with self.assertRaises(TypeError):
            ratio_text("15")


if __name__ == "__main__":
    unittest.main()
