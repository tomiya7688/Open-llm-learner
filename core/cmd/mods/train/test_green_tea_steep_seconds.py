# green_tea_steep_seconds（U5507）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"緑茶の抽出時間の計算、拒否する入力、結果の型と表示を試験する"}}
import unittest

from green_tea_steep_seconds import green_tea_steep_seconds


class GreenTeaSteepSecondsTest(unittest.TestCase):
    # {"責務":{"GreenTeaSteepSecondsTest":"green_tea_steep_seconds の計算結果、拒否する入力、結果の型と表示を試験する"}}

    # 試験名: 秒 = 120 + (100 − 湯温) × 4 を整数で返す
    def test_steep_seconds_formula(self):
        # 100 度なら基準の 120 秒
        self.assertEqual(green_tea_steep_seconds(100), 120)
        # 85 度なら 120 + 15 × 4 = 180 秒
        self.assertEqual(green_tea_steep_seconds(85), 180)
        # 70 度なら 120 + 30 × 4 = 240 秒
        self.assertEqual(green_tea_steep_seconds(70), 240)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            green_tea_steep_seconds(69)
        with self.assertRaises(ValueError):
            green_tea_steep_seconds(101)
        with self.assertRaises(ValueError):
            green_tea_steep_seconds(-1)

    # 試験名: 整数でない入力は ValueError（真偽値も拒否する）
    def test_rejects_non_integer(self):
        with self.assertRaises(ValueError):
            green_tea_steep_seconds("80")
        with self.assertRaises(ValueError):
            green_tea_steep_seconds(80.0)
        with self.assertRaises(ValueError):
            green_tea_steep_seconds(True)

    # 試験名: 結果は秒の整数で、表示は「N 秒」の形
    def test_result_type_and_display(self):
        seconds = green_tea_steep_seconds(85)
        self.assertIsInstance(seconds, int)
        self.assertEqual(f"{seconds} 秒", "180 秒")


if __name__ == "__main__":
    unittest.main()
