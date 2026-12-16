#!/usr/bin/env python3
# 行列の待ち時間の目安（U4420）の試験。窓口の数で割って切り上げること、窓口 0 の拒否を確かめる。
# {"責務":{"QueueWaitTest":"待ち時間の計算と入力の検査を確かめる"},
#  "処理":["窓口の数で割り、切り上げる","窓口が 1 未満なら ValueError にする","不正な人数・分を ValueError にする"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import queue_wait  # noqa: E402


class QueueWaitTest(unittest.TestCase):
    # {"責務":{"test_窓口の数で割り_切り上げる":"7.5 分が 8 分になることを確かめる"},
    #  "処理":["5 人 × 3 分 ÷ 窓口 2 の 7.5 分を切り上げて 8 を確かめる","人数 0 の時 0 を確かめる"],
    #  "引数":{"self":"unittest のテストケース"},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_窓口の数で割り_切り上げる(self):
        self.assertEqual(queue_wait.wait_minutes(5, 3, 2), 8)
        self.assertEqual(queue_wait.wait_minutes(0, 3, 2), 0)

    # {"責務":{"test_窓口が1未満を拒否する":"窓口 0 が ValueError になることを確かめる"},
    #  "処理":["窓口 0 を渡し、ValueError を確かめる"],
    #  "引数":{"self":"unittest のテストケース"},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_窓口が1未満を拒否する(self):
        with self.assertRaises(ValueError):
            queue_wait.wait_minutes(5, 3, 0)

    # {"責務":{"test_不正な人数と分を拒否する":"負の人数・有限でない分が ValueError になることを確かめる"},
    #  "処理":["負の人数と無限大の分を渡し、ValueError を確かめる"],
    #  "引数":{"self":"unittest のテストケース"},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_不正な人数と分を拒否する(self):
        with self.assertRaises(ValueError):
            queue_wait.wait_minutes(-1, 3, 1)
        with self.assertRaises(ValueError):
            queue_wait.wait_minutes(5, float("inf"), 1)


if __name__ == "__main__":
    unittest.main()
