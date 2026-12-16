# clay_shrink（U4713）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"陶土の焼き上がり寸法の計算と拒否する入力を試験する"}}
import unittest

from clay_shrink import fired_size_cm


class FiredSizeCmTest(unittest.TestCase):
    # {"責務":{"FiredSizeCmTest":"fired_size_cm の計算結果と拒否する入力を試験する"}}

    # 作る寸法に収縮率の残りを掛け、焼き上がりの寸法を返す
    def test_multiplies_by_remaining_ratio(self):
        # 20 cm を 12％ 収縮させると 17.6 cm
        self.assertEqual(fired_size_cm(20, 12), 17.6)

    # 結果は小数第一位に丸める
    def test_rounds_to_one_decimal(self):
        # 10 cm を 15％ 収縮させると 8.5 cm（丸めの誤差を含まない値）
        self.assertEqual(fired_size_cm(10, 15), 8.5)

    # 収縮率が 0 以下、または 100 以上の時は拒否する
    def test_rejects_shrink_rate_out_of_range(self):
        with self.assertRaises(ValueError):
            fired_size_cm(20, 0)
        with self.assertRaises(ValueError):
            fired_size_cm(20, -3)
        with self.assertRaises(ValueError):
            fired_size_cm(20, 100)

    # 作る寸法が 0 以下、数値でない、真偽値の時は拒否する
    def test_rejects_invalid_size(self):
        with self.assertRaises(ValueError):
            fired_size_cm(0, 12)
        with self.assertRaises(ValueError):
            fired_size_cm("20", 12)
        with self.assertRaises(ValueError):
            fired_size_cm(True, 12)


if __name__ == "__main__":
    unittest.main()
