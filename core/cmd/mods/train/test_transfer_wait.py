#!/usr/bin/env python3
# 乗り継ぎの待ち時間（transfer_wait）の試験。
# {"責務":{"TransferWaitTest":"transfer_wait が待ち時間を分で返し、日をまたぐ時刻を翌日として扱うことを確かめる"},
#  "処理":["同じ日の待ち時間を確かめる","日をまたぐ時刻を翌日として計算することを確かめる","不正な時刻形式を例外にすることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import transfer_wait  # noqa: E402


class TransferWaitTest(unittest.TestCase):
    # {"責務":{"TransferWaitTest":"乗り継ぎの待ち時間の試験"},"処理":["待ち時間の分数を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_日をまたぐ時刻は翌日として計算する(self):
        # {"責務":{"test_日をまたぐ時刻は翌日として計算する":"出発が到着より前の時刻を翌日の出発として分数を返すことを確かめる"},"処理":["同じ日の例を確かめる","日をまたぐ例を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(transfer_wait.transfer_wait("08:15", "08:40"), 25)
        self.assertEqual(transfer_wait.transfer_wait("23:50", "00:10"), 20)
        self.assertEqual(transfer_wait.transfer_wait("10:00", "10:00"), 0)

    def test_不正な時刻形式は例外にする(self):
        # {"責務":{"test_不正な時刻形式は例外にする":"HH:MM でない、文字列でない入力が ValueError になることを確かめる"},"処理":["不正な時刻を与える"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            transfer_wait.transfer_wait("8:15", "08:40")
        with self.assertRaises(ValueError):
            transfer_wait.transfer_wait("24:00", "08:40")
        with self.assertRaises(ValueError):
            transfer_wait.transfer_wait("08:60", "08:40")
        with self.assertRaises(ValueError):
            transfer_wait.transfer_wait(815, "08:40")


if __name__ == "__main__":
    unittest.main()
