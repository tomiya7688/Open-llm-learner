# photo_print_cost_yen（U5407）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"写真の印刷費の計算、範囲外の拒否、結果の型と表示を試験する"}}
import unittest

from photo_print_cost_yen import photo_print_cost_yen


class PhotoPrintCostYenTest(unittest.TestCase):
    # {"責務":{"PhotoPrintCostYenTest":"photo_print_cost_yen の計算結果と拒否する入力を試験する"}}

    # 試験名: 代表的な値で枚数 × 単価と、50 枚以上の割引を確かめる
    def test_representative_values(self):
        self.assertEqual(photo_print_cost_yen(1, 10)["値"], 10)
        self.assertEqual(photo_print_cost_yen(49, 20)["値"], 980)  # 割引なし
        self.assertEqual(photo_print_cost_yen(50, 20)["値"], 900)  # 1000 の 10 パーセント引き
        self.assertEqual(photo_print_cost_yen(1000, 500)["値"], 450000)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_negative_and_out_of_range(self):
        with self.assertRaises(ValueError):
            photo_print_cost_yen(-1, 100)
        with self.assertRaises(ValueError):
            photo_print_cost_yen(0, 100)
        with self.assertRaises(ValueError):
            photo_print_cost_yen(1001, 100)
        with self.assertRaises(ValueError):
            photo_print_cost_yen(10, 9)
        with self.assertRaises(ValueError):
            photo_print_cost_yen(10, 501)
        with self.assertRaises(ValueError):
            photo_print_cost_yen(10.5, 100)

    # 試験名: 結果の型と表示の形（円）を確かめる
    def test_result_type_and_display(self):
        result = photo_print_cost_yen(50, 20)
        self.assertIsInstance(result["値"], int)
        self.assertEqual(result["表示"], "900 円")
        self.assertEqual(photo_print_cost_yen(1, 10)["表示"], "10 円")


if __name__ == "__main__":
    unittest.main()
