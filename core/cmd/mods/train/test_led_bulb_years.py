# led_bulb_years（U5519）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"使える年数の計算、切り捨て、範囲外の入力の拒否、結果の型と表示を試験する"}}
import unittest

from led_bulb_years import led_bulb_years


class LedBulbYearsTest(unittest.TestCase):
    # {"責務":{"LedBulbYearsTest":"led_bulb_years の計算結果と拒否する入力を試験する"}}

    # 試験名: 年数 = 寿命 ÷ (点灯 × 365) を小数第一位に切り捨てて確かめる
    def test_representative_values(self):
        # 40000 時間 ÷ (4 時間 × 365) = 27.397… → 27.3（切り捨て）
        self.assertEqual(led_bulb_years(40000, 4), 27.3)
        # 40000 時間 ÷ (8 時間 × 365) = 13.698… → 13.6（切り捨て、四捨五入なら 13.7）
        self.assertEqual(led_bulb_years(40000, 8), 13.6)
        # 割り切れる時: 36500 ÷ (0.1 × 365) = 1000.0 年
        self.assertEqual(led_bulb_years(36500, 0.1), 1000.0)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_negative_and_out_of_range(self):
        # 寿命が 1000 時間未満や 100000 時間超は拒否する
        with self.assertRaises(ValueError):
            led_bulb_years(999, 4)
        with self.assertRaises(ValueError):
            led_bulb_years(100001, 4)
        # 点灯時間が 0.1 時間未満や 24 時間超は拒否する
        with self.assertRaises(ValueError):
            led_bulb_years(40000, 0.09)
        with self.assertRaises(ValueError):
            led_bulb_years(40000, 24.5)
        # 負の値は拒否する
        with self.assertRaises(ValueError):
            led_bulb_years(-40000, 4)
        # bool、文字列、NaN は拒否する
        with self.assertRaises(ValueError):
            led_bulb_years(True, 4)
        with self.assertRaises(ValueError):
            led_bulb_years("40000", 4)
        with self.assertRaises(ValueError):
            led_bulb_years(40000, float("nan"))

    # 試験名: 結果は小数第一位までの float で、単位は年
    def test_result_is_float_years(self):
        result = led_bulb_years(40000, 4)
        # 結果の型は float
        self.assertIsInstance(result, float)
        # 表示の形は小数第一位までで「年」を付けて書ける
        self.assertEqual(f"{result:.1f} 年", "27.3 年")


if __name__ == "__main__":
    unittest.main()
