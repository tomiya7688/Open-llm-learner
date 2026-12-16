#!/usr/bin/env python3
# アルバムの冊分けの試験: 割り切れる時・余りがある時・写真が無い時・不正な入力。
# {"責務":{"TestAlbumSplit":"split_into_albums が冊ごとの枚数を正しく分け、不正な入力を拒否することを確かめる"},"処理":["割り切れる時に全冊が同じ枚数になることを確かめる","余りが最後の冊に入ることを確かめる","写真が無い時に空の一覧になることを確かめる","不正な入力で ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import album_split  # noqa: E402


class TestAlbumSplit(unittest.TestCase):
    # {"責務":{"TestAlbumSplit":"冊分けの試験をまとめる"},"処理":["正常系と異常系の試験を実行する"],"引数":[],"戻り値":[],"副作用":{}}

    def test_最後の冊には余りの枚数が入る(self):
        # 10 枚を 4 枚ずつに分けると 4, 4, 2 になる
        self.assertEqual(album_split.split_into_albums(10, 4), [4, 4, 2])
        # 7 枚を 3 枚ずつに分けると 3, 3, 1 になる
        self.assertEqual(album_split.split_into_albums(7, 3), [3, 3, 1])

    def test_割り切れる時は全ての冊が同じ枚数になる(self):
        # 12 枚を 4 枚ずつに分けると 4, 4, 4 になる
        self.assertEqual(album_split.split_into_albums(12, 4), [4, 4, 4])

    def test_写真が無い時は冊を作らない(self):
        # 0 枚なら空の一覧を返す
        self.assertEqual(album_split.split_into_albums(0, 5), [])

    def test_不正な入力はValueErrorにする(self):
        # 負の枚数、一冊 0 枚、整数でない値は拒否する
        for args in [(-1, 4), (10, 0), (10, -2), (10.0, 4), (10, True), ("10", 4)]:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    album_split.split_into_albums(*args)


if __name__ == "__main__":
    unittest.main()
