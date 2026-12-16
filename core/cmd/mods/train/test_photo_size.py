#!/usr/bin/env python3
# 写真の保存容量の試験: MB と枚数の掛け算、GB の換算、不正な入力の拒否。
# {"責務":{"PhotoSizeTest":"storage_estimate が MB と GB を正しく求め、不正な入力を拒否することを確かめる"},
#  "処理":["枚数と大きさの掛け算を確かめる","1024 で割る換算を確かめる","不正な入力が ValueError になることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from photo_size import storage_estimate  # noqa: E402


class PhotoSizeTest(unittest.TestCase):
    # {"責務":{"PhotoSizeTest":"写真の保存容量の試験"},"処理":["MB・GB の換算と不正な入力を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_一枚MBと枚数を掛け_GBは1024で割る(self):
        # {"責務":{"test_一枚MBと枚数を掛け_GBは1024で割る":"MB と GB の換算を確かめる"},"処理":["二千四十八枚・一 MB を求める"],"引数":[],"戻り値":[],"副作用":{}}
        result = storage_estimate(2048, 1)
        self.assertEqual(result, {"MB": 2048, "GB": 2.0})

    def test_小数の大きさも掛け算する(self):
        # {"責務":{"test_小数の大きさも掛け算する":"小数の大きさを確かめる"},"処理":["十枚・二・五 MB を求める"],"引数":[],"戻り値":[],"副作用":{}}
        result = storage_estimate(10, 2.5)
        self.assertEqual(result, {"MB": 25.0, "GB": 25.0 / 1024})

    def test_枚数が〇の時は〇を返す(self):
        # {"責務":{"test_枚数が〇の時は〇を返す":"枚数〇の境界を確かめる"},"処理":["枚数〇を渡す"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(storage_estimate(0, 3), {"MB": 0, "GB": 0.0})

    def test_不正な入力はValueErrorになる(self):
        # {"責務":{"test_不正な入力はValueErrorになる":"負の枚数・非正の大きさ・型違いを拒否することを確かめる"},"処理":["不正な値を渡す"],"引数":[],"戻り値":[],"副作用":{}}
        cases = [(-1, 1), (1.5, 1), (True, 1), (1, 0), (1, -2), (1, "3")]
        for args in cases:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    storage_estimate(*args)


if __name__ == "__main__":
    unittest.main()
