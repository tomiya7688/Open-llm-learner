# bulb_depth（U4507）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"球根の植える深さの範囲計算と不正な高さの拒否を試験する"}}
import unittest

from bulb_depth import bulb_depth_cm


class BulbDepthCmTest(unittest.TestCase):
    # {"責務":{"BulbDepthCmTest":"bulb_depth_cm の範囲計算と拒否する入力を試験する"}}

    # 試験名: 高さの二倍と三倍の範囲に入る
    def test_range_is_twice_to_thrice_height(self):
        # 高さ 4cm の球根は 8cm から 12cm の範囲
        result = bulb_depth_cm(4)
        self.assertEqual(result, {"最小": 8.0, "最大": 12.0})

    # 小数の高さでも二倍と三倍の範囲になる
    def test_decimal_height_is_exact(self):
        result = bulb_depth_cm(2.5)
        self.assertEqual(result, {"最小": 5.0, "最大": 7.5})

    # 0 以下の高さは拒否する
    def test_rejects_non_positive_height(self):
        with self.assertRaises(ValueError):
            bulb_depth_cm(0)
        with self.assertRaises(ValueError):
            bulb_depth_cm(-1)

    # 数値でない値や bool は拒否する
    def test_rejects_non_numeric_height(self):
        with self.assertRaises(ValueError):
            bulb_depth_cm("4")
        with self.assertRaises(ValueError):
            bulb_depth_cm(True)


if __name__ == "__main__":
    unittest.main()
