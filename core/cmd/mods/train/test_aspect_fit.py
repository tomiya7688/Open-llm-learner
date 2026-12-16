#!/usr/bin/env python3
# 縦横比を保つ縮小の試験: 上限より小さい時・大きい時・四捨五入・不正な入力。
# {"責務":{"TestAspectFit":"fit_size が縦横比を保ち、整数で返し、不正な入力を拒否することを確かめる"},"処理":["上限以下では拡大も縮小もしないことを確かめる","上限を超えると幅が上限になり比率が保たれることを確かめる","半分の端数を切り上げることを確かめる","不正な入力で ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aspect_fit  # noqa: E402


class TestAspectFit(unittest.TestCase):
    # {"責務":{"TestAspectFit":"縦横比を保つ縮小の試験をまとめる"},"処理":["正常系と異常系の試験を実行する"],"引数":[],"戻り値":[],"副作用":{}}

    def test_上限より小さい時は元の大きさを返す(self):
        # 幅が上限以下なら、拡大せず元の幅と高さをそのまま返す
        self.assertEqual(aspect_fit.fit_size(300, 200, 600), (300, 200))
        self.assertEqual(aspect_fit.fit_size(500, 333, 500), (500, 333))

    def test_上限より大きい時は幅を上限にし比率を保つ(self):
        # 1000x500 を幅 500 に縮めると高さは 250 になる
        self.assertEqual(aspect_fit.fit_size(1000, 500, 500), (500, 250))
        # 4000x3000 を幅 800 に縮めると高さは 600 になる
        self.assertEqual(aspect_fit.fit_size(4000, 3000, 800), (800, 600))

    def test_高さは四捨五入し半分は切り上げる(self):
        # 999x333 を幅 500 に縮めると高さは 166.67 になり、167 になる
        self.assertEqual(aspect_fit.fit_size(999, 333, 500), (500, 167))
        # 200x1 を幅 100 に縮めると高さは 0.5 になり、切り上げて 1 になる
        self.assertEqual(aspect_fit.fit_size(200, 1, 100), (100, 1))

    def test_不正な入力はValueErrorにする(self):
        # 0 や負の数、整数でない値は拒否する
        for args in [(0, 10, 5), (10, -1, 5), (10, 10, 0), (10.0, 10, 5), (True, 10, 5), ("10", 10, 5)]:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    aspect_fit.fit_size(*args)


if __name__ == "__main__":
    unittest.main()
