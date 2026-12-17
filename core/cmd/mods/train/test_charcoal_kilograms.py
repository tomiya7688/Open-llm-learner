# charcoal_kilograms（U5509）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"炭の必要量の計算、切り上げ、拒否する入力、結果の型と表示を試験する"}}
import unittest

from charcoal_kilograms import charcoal_kilograms


class CharcoalKilogramsTest(unittest.TestCase):
    # {"責務":{"CharcoalKilogramsTest":"charcoal_kilograms の計算結果、拒否する入力、結果の型と表示を試験する"}}

    # 試験名: 量 = 人数 × 時間 × 0.15 を小数第一位に切り上げる
    def test_charcoal_formula_rounds_up(self):
        # 1 × 1 × 0.15 = 0.15 → 切り上げて 0.2
        self.assertEqual(charcoal_kilograms(1, 1), 0.2)
        # 3 × 3 × 0.15 = 1.35 → 切り上げて 1.4
        self.assertEqual(charcoal_kilograms(3, 3), 1.4)
        # 10 × 4 × 0.15 = 6.0 はそのまま 6.0
        self.assertEqual(charcoal_kilograms(10, 4), 6.0)
        # 最大 50 × 12 × 0.15 = 90.0
        self.assertEqual(charcoal_kilograms(50, 12), 90.0)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            charcoal_kilograms(0, 1)
        with self.assertRaises(ValueError):
            charcoal_kilograms(51, 1)
        with self.assertRaises(ValueError):
            charcoal_kilograms(1, 0)
        with self.assertRaises(ValueError):
            charcoal_kilograms(1, 13)
        with self.assertRaises(ValueError):
            charcoal_kilograms(-2, 3)

    # 試験名: 整数でない入力は ValueError（真偽値も拒否する）
    def test_rejects_non_integer(self):
        with self.assertRaises(ValueError):
            charcoal_kilograms(2.0, 3)
        with self.assertRaises(ValueError):
            charcoal_kilograms("2", 3)
        with self.assertRaises(ValueError):
            charcoal_kilograms(True, 3)

    # 試験名: 結果は kg の float で、表示は小数第一位
    def test_result_type_and_display(self):
        kilograms = charcoal_kilograms(3, 3)
        self.assertIsInstance(kilograms, float)
        self.assertEqual(f"{kilograms:.1f} kg", "1.4 kg")


if __name__ == "__main__":
    unittest.main()
