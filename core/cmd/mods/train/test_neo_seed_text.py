# neo_seed_text の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"種の表記・範囲の境界・範囲外と型違いの拒否を試験する"}}
import unittest

from neo_seed_text import seed_line


class SeedLineTest(unittest.TestCase):
    # {"責務":{"SeedLineTest":"seed_line の表記と拒否する入力を試験する"}}

    # 試験名: 種を『seed=数値』の一行にする
    def test_formats_seed_line(self):
        self.assertEqual(seed_line(12345), "seed=12345")
        self.assertEqual(seed_line(0), "seed=0")

    # 試験名: 範囲の上端 2^32 - 1 は受け付け、2^32 は拒否する
    def test_upper_bound_is_exclusive(self):
        self.assertEqual(seed_line(2**32 - 1), "seed=4294967295")
        with self.assertRaises(ValueError):
            seed_line(2**32)

    # 試験名: 負の値は ValueError になる
    def test_negative_seed_is_rejected(self):
        with self.assertRaises(ValueError):
            seed_line(-1)

    # 試験名: bool と int 以外は TypeError になる
    def test_bool_and_non_int_are_rejected(self):
        with self.assertRaises(TypeError):
            seed_line(True)
        with self.assertRaises(TypeError):
            seed_line("12")
        with self.assertRaises(TypeError):
            seed_line(1.0)


if __name__ == "__main__":
    unittest.main()
