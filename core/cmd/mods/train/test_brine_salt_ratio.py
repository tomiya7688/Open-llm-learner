# brine_salt_ratio（U5019）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"塩水の塩の量の計算と、拒否する入力を試験する"}}
import unittest

from brine_salt_ratio import brine_salt_ratio


class BrineSaltRatioTest(unittest.TestCase):
    # {"責務":{"BrineSaltRatioTest":"brine_salt_ratio の塩の量と、拒否する入力を試験する"}}

    # 試験名: 塩の量は水の重さに割合を掛けて求める
    def test_salt_is_water_times_ratio(self):
        # 水 1000 グラムに 5 パーセントなら、塩は 50.0 グラム
        self.assertEqual(brine_salt_ratio(1000, 5)["salt_grams"], 50.0)
        # 水 400 グラムに 10 パーセントなら、塩は 40.0 グラム
        self.assertEqual(brine_salt_ratio(400, 10)["salt_grams"], 40.0)

    # 試験名: 割合の上限 25 パーセントは含み、0 パーセントの水は塩を加えない
    def test_boundary_ratio_and_zero_water(self):
        # 上限の 25 パーセントは許す
        self.assertEqual(brine_salt_ratio(200, 25)["salt_grams"], 50.0)
        # 水が 0 グラムなら塩も 0 グラム
        self.assertEqual(brine_salt_ratio(0, 5)["salt_grams"], 0.0)

    # 試験名: 結果の単位（グラム）と表示の文の形を確かめる
    def test_unit_and_text_form(self):
        result = brine_salt_ratio(1000, 5)
        self.assertEqual(result["unit"], "グラム")
        self.assertEqual(result["text"], "加える塩は 50.0 グラム")

    # 試験名: 割合が 0 以下、または 25 パーセントを超える時は拒否する
    def test_rejects_ratio_out_of_range(self):
        # 0 パーセントは塩分を目標にできないため拒否する
        with self.assertRaises(ValueError):
            brine_salt_ratio(1000, 0)
        # 負の割合
        with self.assertRaises(ValueError):
            brine_salt_ratio(1000, -5)
        # 25 パーセントを超える
        with self.assertRaises(ValueError):
            brine_salt_ratio(1000, 25.1)

    # 試験名: 負の水の量、数値でない入力、無限大は拒否する
    def test_rejects_negative_and_non_numeric(self):
        # 負の水の量
        with self.assertRaises(ValueError):
            brine_salt_ratio(-1000, 5)
        # 文字列は数値として扱わない
        with self.assertRaises(ValueError):
            brine_salt_ratio(1000, "5")
        # 無限大は水の量として扱わない
        with self.assertRaises(ValueError):
            brine_salt_ratio(float("inf"), 5)


if __name__ == "__main__":
    unittest.main()
