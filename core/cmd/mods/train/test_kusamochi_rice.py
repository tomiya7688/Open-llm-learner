# kusamochi_rice（U5203）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"草餅の餅米の量の計算と、範囲外の入力の拒否を試験する"}}
import unittest

from kusamochi_rice import kusamochi_rice


class KusamochiRiceTest(unittest.TestCase):
    # {"責務":{"KusamochiRiceTest":"kusamochi_rice の計算結果と拒否する入力を試験する"}}

    # 試験名: 既定の比 1.5 と指定の比で草の重さに比を掛ける
    def test_multiplies_grass_by_ratio(self):
        # 既定の比 1.5 で 100 グラムは 150 グラム
        self.assertEqual(kusamochi_rice(100), 150)
        # 比 2 を指定すると 3 グラムは 6 グラム
        self.assertEqual(kusamochi_rice(3, 2), 6)
        # 比 1.2 で 100 グラムは 120 グラム
        self.assertEqual(kusamochi_rice(100, 1.2), 120)

    # 試験名: 切り捨てで整数グラムにする
    def test_truncates_to_integer_gram(self):
        # 101 グラムの 1.5 倍は 151.5 で、切り捨てて 151
        self.assertEqual(kusamochi_rice(101), 151)
        # 0.1 倍で 3 グラムは 0.3 で、切り捨てて 0
        self.assertEqual(kusamochi_rice(3, 0.1), 0)

    # 試験名: 範囲外の草の重さや比、数でない入力は ValueError で拒否する
    def test_rejects_out_of_range_or_invalid_input(self):
        with self.assertRaises(ValueError):
            kusamochi_rice(-1)
        with self.assertRaises(ValueError):
            kusamochi_rice(0)
        with self.assertRaises(ValueError):
            kusamochi_rice(5001)
        with self.assertRaises(ValueError):
            kusamochi_rice(100, 0)
        with self.assertRaises(ValueError):
            kusamochi_rice(100, -1)
        with self.assertRaises(ValueError):
            kusamochi_rice(100, 11)
        with self.assertRaises(ValueError):
            kusamochi_rice(True)
        with self.assertRaises(ValueError):
            kusamochi_rice(float("nan"))

    # 試験名: 結果は整数のグラムで返す
    def test_result_is_integer_gram(self):
        result = kusamochi_rice(200)
        # 単位はグラムの整数
        self.assertIsInstance(result, int)
        self.assertEqual(result, 300)


if __name__ == "__main__":
    unittest.main()
