# commute_pass_saving_yen（U5517）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"定期券の差額の計算、負の値や範囲外の入力の拒否、結果の型と表示を試験する"}}
import unittest

from commute_pass_saving_yen import commute_pass_saving_yen


class CommutePassSavingYenTest(unittest.TestCase):
    # {"責務":{"CommutePassSavingYenTest":"commute_pass_saving_yen の計算結果と拒否する入力を試験する"}}

    # 試験名: 差額 = 運賃 × 2 × 回数 − 定期代を代表的な値で確かめる
    def test_representative_values(self):
        # 200 円 × 2 × 20 回 = 8000 円、定期代 5000 円なら差額は 3000 円
        self.assertEqual(commute_pass_saving_yen(200, 20, 5000), 3000)
        # 定期代が一か月分の往復運賃と同じなら差額は 0 円
        self.assertEqual(commute_pass_saving_yen(150, 10, 3000), 0)
        # 運賃 1000 円、31 回、定期代 0 円なら 62000 円
        self.assertEqual(commute_pass_saving_yen(1000, 31, 0), 62000)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_negative_and_out_of_range(self):
        # 運賃が 100 円未満や 1000 円超は拒否する
        with self.assertRaises(ValueError):
            commute_pass_saving_yen(99, 20, 5000)
        with self.assertRaises(ValueError):
            commute_pass_saving_yen(1001, 20, 5000)
        # 回数が 0 や 32 は拒否する
        with self.assertRaises(ValueError):
            commute_pass_saving_yen(200, 0, 5000)
        with self.assertRaises(ValueError):
            commute_pass_saving_yen(200, 32, 5000)
        # 定期代が負の値は拒否する
        with self.assertRaises(ValueError):
            commute_pass_saving_yen(200, 20, -1)
        # 整数でない値と bool は拒否する
        with self.assertRaises(ValueError):
            commute_pass_saving_yen(200.0, 20, 5000)
        with self.assertRaises(ValueError):
            commute_pass_saving_yen(200, True, 5000)

    # 試験名: 結果は整数の円で、差額が負なら負の整数として表示される
    def test_result_is_int_yen(self):
        result = commute_pass_saving_yen(200, 20, 5000)
        # 結果の型は int（端数の無い円）
        self.assertIsInstance(result, int)
        # 表示の形は「3000 円」
        self.assertEqual(f"{result} 円", "3000 円")
        # 定期代の方が高い時は負の整数になる
        negative = commute_pass_saving_yen(100, 1, 1000)
        self.assertEqual(negative, -800)


if __name__ == "__main__":
    unittest.main()
