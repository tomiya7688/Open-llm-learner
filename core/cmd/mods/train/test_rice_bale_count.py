# rice_bale_count（U4822）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"米俵の数と端数の計算、不正な重さの拒否を試験する"}}
import unittest

from rice_bale_count import rice_bale_count


class RiceBaleCountTest(unittest.TestCase):
    # {"責務":{"RiceBaleCountTest":"rice_bale_count の計算結果と拒否する入力を試験する"}}

    # 重さを 60 で割り、端数があれば切り上げて俵数を返す
    def test_rounds_bale_count_up(self):
        self.assertEqual(rice_bale_count(130)["俵数"], 3)
        self.assertEqual(rice_bale_count(120)["俵数"], 2)
        self.assertEqual(rice_bale_count(0)["俵数"], 0)

    # 端数は最後の一俵に入る重さで、割り切れれば 0
    def test_remainder_is_weight_in_last_bale(self):
        self.assertEqual(rice_bale_count(130)["端数"], 10)
        self.assertEqual(rice_bale_count(120)["端数"], 0)
        self.assertEqual(rice_bale_count(59.5)["端数"], 59.5)

    # 負の重さ、非有限の値、真偽値は拒否する
    def test_rejects_invalid_weight(self):
        with self.assertRaises(ValueError):
            rice_bale_count(-1)
        with self.assertRaises(ValueError):
            rice_bale_count(float("inf"))
        with self.assertRaises(ValueError):
            rice_bale_count(True)


if __name__ == "__main__":
    unittest.main()
