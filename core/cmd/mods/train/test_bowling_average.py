# bowling_average（U5422）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"ボウリングの平均点の計算と、拒否する入力を試験する"}}
import unittest

from bowling_average import bowling_average


class BowlingAverageTest(unittest.TestCase):
    # {"責務":{"BowlingAverageTest":"bowling_average の平均点、四捨五入、範囲外の拒否、結果の単位と表示を試験する"}}

    # 試験名: 平均点は小数第一位に四捨五入する（370 ÷ 3 = 123.33… → 123.3）
    def test_typical_average_rounded_to_one_decimal(self):
        self.assertEqual(bowling_average([100, 120, 150])["average"], 123.3)

    # 試験名: 割り切れる平均と全ストライク、全ガター
    def test_exact_values(self):
        self.assertEqual(bowling_average([150, 151])["average"], 150.5)
        self.assertEqual(bowling_average([300] * 12)["average"], 300.0)
        self.assertEqual(bowling_average([0] * 10)["average"], 0.0)

    # 試験名: 0.05 のような境目は四捨五入（ROUND_HALF_UP）で 0.1 になる
    def test_half_up_at_boundary(self):
        self.assertEqual(bowling_average([1] + [0] * 19)["average"], 0.1)

    # 試験名: 空の一覧は ValueError
    def test_rejects_empty(self):
        with self.assertRaises(ValueError):
            bowling_average([])

    # 試験名: 負の値や範囲外の得点は ValueError
    def test_rejects_negative_and_out_of_range(self):
        with self.assertRaises(ValueError):
            bowling_average([-1, 100])
        with self.assertRaises(ValueError):
            bowling_average([301])

    # 試験名: 整数でない得点（bool、小数）と一覧でない入力も ValueError
    def test_rejects_non_integer_or_non_list(self):
        with self.assertRaises(ValueError):
            bowling_average([True, 100])
        with self.assertRaises(ValueError):
            bowling_average([100.5])
        with self.assertRaises(ValueError):
            bowling_average(100)

    # 試験名: 結果の単位（点）と表示の形
    def test_unit_and_text(self):
        result = bowling_average([100, 120, 150])
        self.assertEqual(result["unit"], "点")
        self.assertIsInstance(result["average"], float)
        self.assertEqual(result["text"], "平均点は 123.3 点です")


if __name__ == "__main__":
    unittest.main()
