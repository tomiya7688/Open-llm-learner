# 判断: 純粋関数。副作用なし。
import math
import unittest

from neo_throttle_ratio_check import neo_throttle_ratio_check


class TestNeoThrottleRatioCheck(unittest.TestCase):
    # 正常系: 範囲内の値は ok
    def test_正常系(self):
        self.assertEqual(neo_throttle_ratio_check(0.5), {"ok": True, "problems": []})

    # 境界: 下限 0.05 と上限 1.0 は範囲内、その外側は問題
    def test_境界(self):
        self.assertTrue(neo_throttle_ratio_check(0.05)["ok"])
        self.assertTrue(neo_throttle_ratio_check(1.0)["ok"])
        for bad in [0.0, 0.049999, 1.0000001, -0.5, 2.0]:
            with self.subTest(bad=bad):
                result = neo_throttle_ratio_check(bad)
                self.assertFalse(result["ok"])
                self.assertEqual(result["problems"], ["使う割合が範囲外"])

    # 境界: NaN は範囲外として問題になる
    def test_境界_NaNは範囲外(self):
        result = neo_throttle_ratio_check(math.nan)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["使う割合が範囲外"])

    # 型エラー: 数値型以外（bool・str・None を含む）は TypeError
    def test_型エラー(self):
        for bad in [True, False, "0.5", None, [0.5]]:
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    neo_throttle_ratio_check(bad)


if __name__ == "__main__":
    unittest.main()
