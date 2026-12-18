# 判断: 純粋関数。副作用なし。
import math
import unittest

from neo_throttle_ratio_text import neo_throttle_ratio_text


class TestNeoThrottleRatioText(unittest.TestCase):
    # 正常系: 割合を百分率の文言にする
    def test_正常系(self):
        self.assertEqual(neo_throttle_ratio_text(0.5), "50% まで使う")
        self.assertEqual(neo_throttle_ratio_text(1.0), "100% まで使う")

    # 境界: 0 と 1 の両端、四捨五入（小数第1位の 0.5 は切り上げ）
    def test_境界(self):
        self.assertEqual(neo_throttle_ratio_text(0.0), "0% まで使う")
        self.assertEqual(neo_throttle_ratio_text(0.125), "13% まで使う")
        self.assertEqual(neo_throttle_ratio_text(0.124), "12% まで使う")
        self.assertEqual(neo_throttle_ratio_text(0.999), "100% まで使う")

    # 境界: 範囲外と NaN は ValueError
    def test_境界_範囲外は値エラー(self):
        for bad in [-0.01, 1.01, math.nan]:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    neo_throttle_ratio_text(bad)

    # 型エラー: 数値型以外（bool・str・None を含む）は TypeError
    def test_型エラー(self):
        for bad in [True, "0.5", None, [0.5]]:
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    neo_throttle_ratio_text(bad)


if __name__ == "__main__":
    unittest.main()
