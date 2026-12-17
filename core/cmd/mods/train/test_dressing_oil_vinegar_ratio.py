import unittest

from dressing_oil_vinegar_ratio import dressing_oil_vinegar_ratio


class DressingOilVinegarRatioTest(unittest.TestCase):
    # 代表的な値で、式 油 ÷ 酢 と小数第二位への四捨五入を確かめる
    def test_normal_values(self):
        self.assertEqual(dressing_oil_vinegar_ratio(30, 10)["値"], 3.0)
        self.assertEqual(dressing_oil_vinegar_ratio(10, 30)["値"], 0.33)
        # 5 ÷ 8 = 0.625 は四捨五入（切り上げ）して 0.63
        self.assertEqual(dressing_oil_vinegar_ratio(5, 8)["値"], 0.63)
        self.assertEqual(dressing_oil_vinegar_ratio(1000, 1)["値"], 1000.0)

    # 負の値や範囲外の入力は ValueError
    def test_out_of_range_raises(self):
        for oil, vinegar in [(0, 10), (1001, 10), (-1, 10), (10, 0), (10, 1001), (True, 10)]:
            with self.assertRaises(ValueError):
                dressing_oil_vinegar_ratio(oil, vinegar)

    # 結果は float で、表示は倍を表す小数第二位の形
    def test_result_type_and_display(self):
        result = dressing_oil_vinegar_ratio(30, 10)
        self.assertIsInstance(result["値"], float)
        self.assertEqual(result["表示"], "3.00 倍")


if __name__ == "__main__":
    unittest.main()
