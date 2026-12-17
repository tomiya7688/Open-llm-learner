import unittest

from ume_salt_grams import ume_salt_grams


class UmeSaltGramsTest(unittest.TestCase):
    # 代表的な値で、式 梅の重さ × 0.2 と小数第一位への四捨五入を確かめる
    def test_normal_values(self):
        self.assertEqual(ume_salt_grams(1000)["値"], 200.0)
        self.assertEqual(ume_salt_grams(100)["値"], 20.0)
        self.assertEqual(ume_salt_grams(10000)["値"], 2000.0)
        # 103 × 0.2 = 20.6 は小数第一位で 20.6 のまま
        self.assertEqual(ume_salt_grams(103)["値"], 20.6)
        # 1234 × 0.2 = 246.8
        self.assertEqual(ume_salt_grams(1234)["値"], 246.8)

    # 負の値や範囲外の入力は ValueError
    def test_out_of_range_raises(self):
        for grams in [99, 10001, -500, 0, False, "1000"]:
            with self.assertRaises(ValueError):
                ume_salt_grams(grams)

    # 結果は float で、表示はグラムを表す小数第一位の形
    def test_result_type_and_display(self):
        result = ume_salt_grams(1000)
        self.assertIsInstance(result["値"], float)
        self.assertEqual(result["表示"], "200.0 g")


if __name__ == "__main__":
    unittest.main()
