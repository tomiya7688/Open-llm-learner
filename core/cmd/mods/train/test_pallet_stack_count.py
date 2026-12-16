# pallet_stack_count（U5015）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"段数の計算、積める箱の数の計算、入力の検査を試験する"}}
import unittest

from pallet_stack_count import pallet_stack_count


class PalletStackCountTest(unittest.TestCase):
    # {"責務":{"PalletStackCountTest":"pallet_stack_count の計算結果と拒否する入力を試験する"}}

    # 試験名: 段数は制限の高さを箱の高さで割って切り捨て、箱の数は段数に一段の箱の数を掛ける
    def test_floor_tiers_and_total_boxes(self):
        # 制限 120 を箱 30 で割ると 4 段。一段 6 箱で 24 箱
        result = pallet_stack_count(30, 120, 6)
        self.assertEqual(result, {"段数": 4, "積める箱の数": 24})

    # 試験名: 割り切れない時は段数を切り捨てる
    def test_remainder_is_discarded(self):
        # 制限 100 を箱 30 で割ると 3.33… で 3 段。一段 6 箱で 18 箱
        result = pallet_stack_count(30, 100, 6)
        self.assertEqual(result, {"段数": 3, "積める箱の数": 18})

    # 試験名: 箱の高さと制限の高さが同じなら、一段だけになる
    def test_exact_fit_is_one_tier(self):
        result = pallet_stack_count(25, 25, 4)
        self.assertEqual(result, {"段数": 1, "積める箱の数": 4})

    # 試験名: 小数の高さでも誤差で段数が減らない
    def test_decimal_heights_do_not_lose_a_tier(self):
        # 0.3 を 0.1 で割ると 3 段（浮動小数では 2.999… になりやすい）
        result = pallet_stack_count(0.1, 0.3, 1)
        self.assertEqual(result, {"段数": 3, "積める箱の数": 3})

    # 試験名: 結果の単位（段）と値の型、キーの形を確かめる
    def test_unit_keys_and_int_type(self):
        result = pallet_stack_count(10, 50, 2)
        self.assertEqual(sorted(result.keys()), sorted(["段数", "積める箱の数"]))
        self.assertIsInstance(result["段数"], int)
        self.assertIsInstance(result["積める箱の数"], int)

    # 試験名: 箱が制限の高さを超える時は拒否する
    def test_rejects_box_taller_than_limit(self):
        with self.assertRaises(ValueError):
            pallet_stack_count(120, 100, 1)

    # 試験名: 高さが 0 以下・数値でない時、一段の箱の数が不正な時は拒否する
    def test_rejects_invalid_values(self):
        with self.assertRaises(ValueError):
            pallet_stack_count(0, 100, 1)
        with self.assertRaises(ValueError):
            pallet_stack_count(10, -5, 1)
        with self.assertRaises(ValueError):
            pallet_stack_count("10", 100, 1)
        with self.assertRaises(ValueError):
            pallet_stack_count(10, 100, 0)
        with self.assertRaises(ValueError):
            pallet_stack_count(10, 100, 2.5)
        with self.assertRaises(ValueError):
            pallet_stack_count(10, 100, True)


if __name__ == "__main__":
    unittest.main()
