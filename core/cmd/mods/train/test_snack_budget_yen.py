# snack_budget_yen（U5524）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"人数と一人の予算から予算の合計を求める関数の計算結果、拒否する入力、結果の型と表示を試験する"}}
import unittest

from snack_budget_yen import snack_budget_yen


class SnackBudgetYenTest(unittest.TestCase):
    # {"責務":{"SnackBudgetYenTest":"snack_budget_yen の計算結果、拒否する入力、結果の型と表示を試験する"}}

    # 試験名: 代表的な値で 人数 × 一人 × 1.1 を 10 円単位に切り上げた値になる
    def test_representative_values(self):
        # 10 人 × 500 円 × 1.1 = 5500 円（ちょうど 10 円単位）
        self.assertEqual(snack_budget_yen(10, 500)["値"], 5500)
        # 3 人 × 333 円 × 1.1 = 1098.9 円なので 10 円単位の切り上げで 1100 円
        self.assertEqual(snack_budget_yen(3, 333)["値"], 1100)
        # 1 人 × 50 円 × 1.1 = 55 円なので切り上げて 60 円
        self.assertEqual(snack_budget_yen(1, 50)["値"], 60)
        # 4 人 × 1000 円 × 1.1 = 4400 円（ちょうど 10 円単位）
        self.assertEqual(snack_budget_yen(4, 1000)["値"], 4400)
        # 最大の 200 人 × 3000 円 × 1.1 = 660000 円
        self.assertEqual(snack_budget_yen(200, 3000)["値"], 660000)

    # 試験名: 負の値や範囲外の入力は ValueError にする
    def test_rejects_negative_and_out_of_range(self):
        with self.assertRaises(ValueError):
            snack_budget_yen(-1, 500)
        with self.assertRaises(ValueError):
            snack_budget_yen(0, 500)
        with self.assertRaises(ValueError):
            snack_budget_yen(201, 500)
        with self.assertRaises(ValueError):
            snack_budget_yen(10, 49)
        with self.assertRaises(ValueError):
            snack_budget_yen(10, 3001)
        # 人数と金額は整数だけ受け付ける（小数を拒否する）
        with self.assertRaises(ValueError):
            snack_budget_yen(10.5, 500)
        # 数値でない入力（文字列と bool）も拒否する
        with self.assertRaises(ValueError):
            snack_budget_yen("10", 500)
        with self.assertRaises(ValueError):
            snack_budget_yen(True, 500)

    # 試験名: 結果の単位と表示の形を確かめる
    def test_unit_and_display(self):
        result = snack_budget_yen(10, 500)
        # 結果は辞書で、値は int、単位は円
        self.assertIsInstance(result, dict)
        self.assertIsInstance(result["値"], int)
        self.assertEqual(result["単位"], "円")
        # 表示は金額と単位の文字列
        self.assertEqual(result["表示"], "5500 円")


if __name__ == "__main__":
    unittest.main()
