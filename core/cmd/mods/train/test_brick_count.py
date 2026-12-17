# brick_count（U5308）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"レンガの枚数の計算、拒否する入力、結果の単位と表示を試験する"}}
import unittest

from brick_count import brick_count


class BrickCountTest(unittest.TestCase):
    # {"責務":{"BrickCountTest":"brick_count の計算結果、拒否する入力、結果の単位と表示を試験する"}}

    # 試験名: 縦と横を切り上げて求め、1.05 倍して切り上げる
    def test_counts_with_five_percent_margin(self):
        # 壁 100 × 50 cm、レンガ 20 × 10 cm: 横 5、縦 5、25 × 1.05 = 26.25 を切り上げて 27
        self.assertEqual(brick_count(100, 50, 20, 10)["count"], 27)
        # 壁 100 × 100 cm、レンガ 10 × 10 cm: 100 × 1.05 = 105（誤差で 106 にならない）
        self.assertEqual(brick_count(100, 100, 10, 10)["count"], 105)
        # 端数のある寸法は、枚数を切り上げてから 1.05 倍する（縦 ceil(45/10)=5、横 ceil(33/10)=4、20 × 1.05 = 21）
        self.assertEqual(brick_count(33, 45, 10, 10)["count"], 21)

    # 試験名: 0 以下、範囲外（5000 超）、数値でない入力は ValueError
    def test_rejects_negative_and_out_of_range(self):
        with self.assertRaises(ValueError):
            brick_count(-100, 50, 20, 10)
        with self.assertRaises(ValueError):
            brick_count(100, 0, 20, 10)
        with self.assertRaises(ValueError):
            brick_count(100, 50, 0.5, 10)
        with self.assertRaises(ValueError):
            brick_count(100, 50, 20, 5001)
        with self.assertRaises(ValueError):
            brick_count(100, 50, "20", 10)
        with self.assertRaises(ValueError):
            brick_count(100, float("inf"), 20, 10)

    # 試験名: 範囲の両端は受け付け、結果は単位（枚）の整数と表示の形で返す
    def test_boundary_and_result_form(self):
        # 寸法 1 cm の境界（1 × 1 × 1.05 を切り上げて 2）と 5000 cm の境界を受け付ける
        self.assertEqual(brick_count(1, 1, 1, 1)["count"], 2)
        result = brick_count(5000, 5000, 1, 1)
        self.assertEqual(result["count"], 26250000)
        self.assertIsInstance(result["count"], int)
        self.assertEqual(result["unit"], "枚")
        self.assertEqual(brick_count(100, 100, 10, 10)["text"], "105 枚")


if __name__ == "__main__":
    unittest.main()
