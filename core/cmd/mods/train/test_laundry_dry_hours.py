# laundry_dry_hours（U5304）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"洗濯物の乾く時間の式、範囲外・未知の生地の拒否、結果の型と表示を試験する"}}
import unittest

from laundry_dry_hours import laundry_dry_hours


class LaundryDryHoursTest(unittest.TestCase):
    # {"責務":{"LaundryDryHoursTest":"laundry_dry_hours の代表値、拒否する入力、結果の型を試験する"}}

    # 試験名: 湿度 50 パーセントでは基準の時間、湿度で係数が変わる
    def test_typical_values(self):
        # 綿は湿度 50 パーセントで基準の 2.0 時間
        self.assertEqual(laundry_dry_hours("綿", 50), 2.0)
        # 綿は湿度 100 パーセントで係数 1.5 なので 3.0 時間
        self.assertEqual(laundry_dry_hours("綿", 100), 3.0)
        # 綿は湿度 20 パーセントで係数 0.7 なので 1.4 時間
        self.assertEqual(laundry_dry_hours("綿", 20), 1.4)
        # デニムは湿度 100 パーセントで 4.5 時間
        self.assertEqual(laundry_dry_hours("デニム", 100), 4.5)
        # 化繊は湿度 50 パーセントで基準の 1.2 時間
        self.assertEqual(laundry_dry_hours("化繊", 50), 1.2)

    # 試験名: 小数第一位の端数は四捨五入される
    def test_rounds_to_one_decimal(self):
        # 化繊は湿度 20 パーセントで 0.84 時間になり、0.8 時間に丸める
        self.assertEqual(laundry_dry_hours("化繊", 20), 0.8)
        # 化繊は湿度 100 パーセントで 1.8 時間
        self.assertEqual(laundry_dry_hours("化繊", 100), 1.8)

    # 試験名: 湿度が範囲外、負の値、未知の生地、数値でない入力は ValueError
    def test_rejects_out_of_range_and_unknown(self):
        with self.assertRaises(ValueError):
            laundry_dry_hours("綿", 19)
        with self.assertRaises(ValueError):
            laundry_dry_hours("綿", 101)
        with self.assertRaises(ValueError):
            laundry_dry_hours("綿", -1)
        with self.assertRaises(ValueError):
            laundry_dry_hours("麻", 50)
        with self.assertRaises(ValueError):
            laundry_dry_hours("綿", True)

    # 試験名: 結果は float の時間で、表示の形は「2.4時間」になる
    def test_result_is_float_hours(self):
        result = laundry_dry_hours("綿", 70)
        self.assertIsInstance(result, float)
        self.assertEqual(result, 2.4)
        self.assertEqual(f"{result}時間", "2.4時間")


if __name__ == "__main__":
    unittest.main()
