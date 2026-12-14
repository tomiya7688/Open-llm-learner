# 漆の乾燥の目安の表引き（U2401）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"表引き・湿度の最も近い行・温度の直線補間・範囲外・不正入力を確かめる"},
#  "処理":["表の点と一致する温度を確かめる","温度の直線補間を確かめる","湿度の最も近い行の選択と同距離の扱いを確かめる","範囲外の ValueError を確かめる","不正な表と不正な数の ValueError を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest

import lacquer_tools as lt

# 試験専用の仮の表（実際の乾燥の数値ではない。モジュールは表を持たないため、試験ごとに渡す）
_TABLE = {
    40: [(10, 8.0), (20, 6.0), (30, 4.0)],
    60: [(10, 12.0), (30, 8.0)],
}


# {"責務":{"LacquerToolsTest":"lacquer_tools の表引き・補間・範囲・不正入力を確かめる unittest の試験群"}}
class LacquerToolsTest(unittest.TestCase):

    # {"責務":{"test_exact_point":"表の点と一致する温度ではその時間を返すことを確かめる"}}
    def test_exact_point(self):
        self.assertEqual(lt.dry_hours(_TABLE, 20, 40), 6.0)
        self.assertEqual(lt.dry_hours(_TABLE, 10, 60), 12.0)

    # {"責務":{"test_linear_interpolation":"前後の二点の間の温度で直線補間された時間を返すことを確かめる"}}
    def test_linear_interpolation(self):
        # 10℃(8.0) と 20℃(6.0) の中間 15℃ は 7.0
        self.assertAlmostEqual(lt.dry_hours(_TABLE, 15, 40), 7.0)
        # 20℃(6.0) から 30℃(4.0) の 25℃ は 5.0
        self.assertAlmostEqual(lt.dry_hours(_TABLE, 25, 40), 5.0)
        # 補間の位置が 1/4 の 12.5℃ は 8.0 + (6.0 - 8.0) * 0.25 = 7.5
        self.assertAlmostEqual(lt.dry_hours(_TABLE, 12.5, 40), 7.5)

    # {"責務":{"test_nearest_humidity_row":"湿度は補間せず、表にある値のうち最も近い行を使うことを確かめる"}}
    def test_nearest_humidity_row(self):
        # 湿度 45 は 40 に近いので、40 の行を使う（20℃は 6.0）
        self.assertEqual(lt.dry_hours(_TABLE, 20, 45), 6.0)
        # 湿度 55 は 60 に近いので、60 の行を使う（30℃は 8.0）
        self.assertEqual(lt.dry_hours(_TABLE, 30, 55), 8.0)
        # 湿度が表より外でも、最も近い行（ここでは 60）を使う
        self.assertEqual(lt.dry_hours(_TABLE, 30, 99), 8.0)

    # {"責務":{"test_humidity_tie_uses_lower":"湿度が二行から等距離のとき小さい方の行を使うことを確かめる"}}
    def test_humidity_tie_uses_lower(self):
        # 湿度 50 は 40 と 60 から等距離なので、小さい方の 40 の行を使う
        self.assertEqual(lt.dry_hours(_TABLE, 20, 50), 6.0)

    # {"責務":{"test_input_order_does_not_matter":"温度の順序が逆の表でも同じ結果になることを確かめる"}}
    def test_input_order_does_not_matter(self):
        reversed_table = {40: [(30, 4.0), (10, 8.0), (20, 6.0)], 60: [(30, 8.0), (10, 12.0)]}
        self.assertAlmostEqual(lt.dry_hours(reversed_table, 15, 40), 7.0)

    # {"責務":{"test_single_point_row":"一点だけの行は、その温度と一致する時だけ値を返すことを確かめる"}}
    def test_single_point_row(self):
        table = {50: [(20, 5.0)]}
        self.assertEqual(lt.dry_hours(table, 20, 50), 5.0)
        with self.assertRaises(ValueError):
            lt.dry_hours(table, 21, 50)

    # {"責務":{"test_out_of_range":"温度が選んだ行の範囲外のとき ValueError になることを確かめる"}}
    def test_out_of_range(self):
        with self.assertRaises(ValueError):
            lt.dry_hours(_TABLE, 9.9, 40)
        with self.assertRaises(ValueError):
            lt.dry_hours(_TABLE, 30.1, 40)
        # 湿度 60 の行は 10〜30℃なので、30 を超える温度は範囲外
        with self.assertRaises(ValueError):
            lt.dry_hours(_TABLE, 31, 60)

    # {"責務":{"test_invalid_table":"空の表・形の不正・重複などを ValueError にすることを確かめる"}}
    def test_invalid_table(self):
        bad_tables = [
            {},
            [(10, 8.0)],
            {40: []},
            {40: "abc"},
            {40: [(10, 8.0, 1)]},
            {40: [(10, 8.0), (10, 9.0)]},
            {40: [(10, float("nan"))]},
            {40: [(True, 8.0)]},
        ]
        for table in bad_tables:
            with self.subTest(table=table):
                with self.assertRaises(ValueError):
                    lt.dry_hours(table, 10, 40)

    # {"責務":{"test_invalid_numbers":"温度・湿度が数でない・bool・有限でない値のとき ValueError になることを確かめる"}}
    def test_invalid_numbers(self):
        for temp, humidity in [
            ("20", 40),
            (20, "40"),
            (None, 40),
            (True, 40),
            (20, False),
            (float("nan"), 40),
            (20, float("inf")),
        ]:
            with self.subTest(temp=temp, humidity=humidity):
                with self.assertRaises(ValueError):
                    lt.dry_hours(_TABLE, temp, humidity)

    # {"責務":{"test_returns_float":"整数で与えた温度と時間でも float で返すことを確かめる"}}
    def test_returns_float(self):
        result = lt.dry_hours(_TABLE, 20, 40)
        self.assertIsInstance(result, float)


if __name__ == "__main__":
    unittest.main()
