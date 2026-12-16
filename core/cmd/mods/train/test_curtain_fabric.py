# curtain_fabric（U4617）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"カーテンの布の幅の計算と、拒否する入力を試験する"}}
import unittest

from curtain_fabric import curtain_fabric_width_cm


class CurtainFabricWidthTest(unittest.TestCase):
    # {"責務":{"CurtainFabricWidthTest":"curtain_fabric_width_cm の計算結果と拒否する入力を試験する"}}

    # 試験名: 窓の幅に倍率を掛けて返す
    def test_window_width_times_ratio(self):
        self.assertEqual(curtain_fabric_width_cm(100, 2), 200.0)
        self.assertEqual(curtain_fabric_width_cm(150, 1.5), 225.0)
        self.assertEqual(curtain_fabric_width_cm(150, 3), 450.0)
        self.assertEqual(curtain_fabric_width_cm(137.5, 2), 275.0)

    # 倍率が 1.5 未満、または 3 を超える時は拒否する
    def test_rejects_ratio_out_of_range(self):
        with self.assertRaises(ValueError):
            curtain_fabric_width_cm(100, 1.4)
        with self.assertRaises(ValueError):
            curtain_fabric_width_cm(100, 3.1)
        with self.assertRaises(ValueError):
            curtain_fabric_width_cm(100, 0)

    # 窓の幅が 0 以下の時は拒否する
    def test_rejects_zero_or_negative_width(self):
        with self.assertRaises(ValueError):
            curtain_fabric_width_cm(0, 2)
        with self.assertRaises(ValueError):
            curtain_fabric_width_cm(-100, 2)

    # 数値でない値、真偽値、有限でない値は拒否する
    def test_rejects_non_number(self):
        with self.assertRaises(ValueError):
            curtain_fabric_width_cm("100", 2)
        with self.assertRaises(ValueError):
            curtain_fabric_width_cm(100, True)
        with self.assertRaises(ValueError):
            curtain_fabric_width_cm(float("inf"), 2)


if __name__ == "__main__":
    unittest.main()
