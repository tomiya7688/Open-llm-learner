#!/usr/bin/env python3
# ケーキの切り分けの試験: 角度が整数であること・合計が 360 度になること・余りの配り方・不正な入力。
# {"責務":{"TestCakeSlices":"slice_angles が整数の角度を合計 360 度で返し、不正な入力を拒否することを確かめる"},"処理":["角度が全て整数で合計 360 になることを確かめる","余りが先頭の切れに一度ずつ配られることを確かめる","人数 1 の時に 360 の一切れになることを確かめる","不正な入力で ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cake_slices  # noqa: E402


class TestCakeSlices(unittest.TestCase):
    # {"責務":{"TestCakeSlices":"ケーキの切り分けの試験をまとめる"},"処理":["正常系と異常系の試験を実行する"],"引数":[],"戻り値":[],"副作用":{}}

    def test_角度は整数で合計が360度になる(self):
        # 人数を変えても、全ての角度が整数で合計が 360 になる
        for people in range(1, 361):
            with self.subTest(people=people):
                angles = cake_slices.slice_angles(people)
                self.assertEqual(len(angles), people)
                self.assertTrue(all(isinstance(a, int) for a in angles))
                self.assertEqual(sum(angles), 360)

    def test_余りは先頭の切れに一度ずつ配る(self):
        # 360 を 7 人で割ると 51 度余り 3 度。先頭の 3 切れが 52 度になる
        self.assertEqual(cake_slices.slice_angles(7), [52, 52, 52, 51, 51, 51, 51])
        # 割り切れる時は全て同じ角度になる
        self.assertEqual(cake_slices.slice_angles(4), [90, 90, 90, 90])

    def test_人数1の時は360度の一切れになる(self):
        # 一人なら全体の 360 度がそのまま一切れになる
        self.assertEqual(cake_slices.slice_angles(1), [360])

    def test_不正な入力はValueErrorにする(self):
        # 0 人、負の人数、361 人以上、整数でない値は拒否する
        for people in [0, -3, 361, 2.0, True, "4"]:
            with self.subTest(people=people):
                with self.assertRaises(ValueError):
                    cake_slices.slice_angles(people)


if __name__ == "__main__":
    unittest.main()
