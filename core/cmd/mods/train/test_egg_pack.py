# egg_pack（U4612）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"卵のパック数の計算と拒否する入力を試験する"}}
import unittest

from egg_pack import egg_packs_needed


class EggPackTest(unittest.TestCase):
    # {"責務":{"EggPackTest":"egg_packs_needed の計算結果と拒否する入力を試験する"}}

    # 試験名: 数を個数で割り、余りがあれば切り上げる
    def test_divides_and_rounds_up_when_remainder(self):
        # 十個を六個入りで割ると余りがあるので二パック、十二個なら余りなしで二パック
        self.assertEqual(egg_packs_needed(10, 6), 2)
        self.assertEqual(egg_packs_needed(12, 6), 2)
        self.assertEqual(egg_packs_needed(13, 6), 3)
        # 卵が 0 個なら 0 パック
        self.assertEqual(egg_packs_needed(0, 10), 0)

    # 個数が 1 未満の時は拒否する
    def test_rejects_pack_size_below_one(self):
        with self.assertRaises(ValueError):
            egg_packs_needed(10, 0)
        with self.assertRaises(ValueError):
            egg_packs_needed(10, -6)

    # 整数でない値や負の卵の数は拒否する
    def test_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            egg_packs_needed(-1, 6)
        with self.assertRaises(ValueError):
            egg_packs_needed(10.0, 6)
        with self.assertRaises(ValueError):
            egg_packs_needed(10, True)
