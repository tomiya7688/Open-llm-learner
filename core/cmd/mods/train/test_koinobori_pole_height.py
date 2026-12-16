# koinobori_pole_height（U5204）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"鯉のぼりの竿の高さの計算と、範囲外の入力の拒否を試験する"}}
import unittest

from koinobori_pole_height import koinobori_pole_height


class KoinoboriPoleHeightTest(unittest.TestCase):
    # {"責務":{"KoinoboriPoleHeightTest":"koinobori_pole_height の計算結果と拒否する入力を試験する"}}

    # 試験名: 長さに 1.2 を掛けて余りを足す
    def test_multiplies_length_and_adds_rope(self):
        # 100 センチメートルは 120 センチメートル、余り 0 のまま
        self.assertEqual(koinobori_pole_height(100, 0), 120)
        # 余り 10 センチメートルを足すと 130 センチメートル
        self.assertEqual(koinobori_pole_height(100, 10), 130)

    # 試験名: 小数になった結果は整数センチメートルに切り上げる
    def test_rounds_up_to_integer(self):
        # 100 に 0.5 を足すと 120.5 で、切り上げて 121
        self.assertEqual(koinobori_pole_height(100, 0.5), 121)
        # 長さ 1 は 1.2 で、切り上げて 2
        self.assertEqual(koinobori_pole_height(1, 0), 2)

    # 試験名: 範囲外や数でない入力は ValueError で拒否する
    def test_rejects_out_of_range_or_invalid_input(self):
        with self.assertRaises(ValueError):
            koinobori_pole_height(0, 0)
        with self.assertRaises(ValueError):
            koinobori_pole_height(1001, 0)
        with self.assertRaises(ValueError):
            koinobori_pole_height(100, -1)
        with self.assertRaises(ValueError):
            koinobori_pole_height(100, 1001)
        with self.assertRaises(ValueError):
            koinobori_pole_height("100", 0)
        with self.assertRaises(ValueError):
            koinobori_pole_height(100, float("inf"))

    # 試験名: 結果は整数のセンチメートルで返す
    def test_result_is_integer_cm(self):
        result = koinobori_pole_height(50, 5)
        # 単位はセンチメートルの整数
        self.assertIsInstance(result, int)
        self.assertEqual(result, 65)


if __name__ == "__main__":
    unittest.main()
