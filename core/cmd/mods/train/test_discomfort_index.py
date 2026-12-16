# discomfort_index（U4513）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"不快指数の計算と拒否する入力を試験する"}}
import unittest

from discomfort_index import discomfort_index


class DiscomfortIndexTest(unittest.TestCase):
    # {"責務":{"DiscomfortIndexTest":"discomfort_index の計算結果と拒否する入力を試験する"}}

    # 試験名: 気温と湿度の式の値が既知の値と一致する
    def test_matches_known_values(self):
        # 気温 30 度、湿度 70% の不快指数は 81.4（式の値 81.38 を小数第一位に丸める）
        self.assertEqual(discomfort_index(30, 70), 81.4)
        # 気温 20 度、湿度 60% の不快指数は 65.8（式の値 65.8 を小数第一位に丸める）
        self.assertEqual(discomfort_index(20, 60), 65.8)

    # 湿度が 0 から 100 の範囲外、または値が不正なら拒否する
    def test_rejects_bad_inputs(self):
        cases = [(20, -1), (20, 101), ("20", 50), (20, True), (float("nan"), 50)]
        for temp, humidity in cases:
            with self.subTest(temp=temp, humidity=humidity):
                with self.assertRaises(ValueError):
                    discomfort_index(temp, humidity)
