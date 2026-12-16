#!/usr/bin/env python3
# 駐車料金の試験（U4408）。区切りごとの料金、切り上げ、上限額、日をまたぐ計算、不正な入力の ValueError を確かめる。
# {"責務":{"ParkingFeeTest":"parking_charge の振る舞いを確かめる"},
#  "処理":["区切りごとの料金と切り上げを確かめる","上限額で止まることを確かめる","日をまたぐ時の計算を確かめる","不正な入力で ValueError になることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import parking_fee  # noqa: E402

# 試験用の料金表。30 分ごとに 200 円、上限 1000 円。
RATE = {"block_minutes": 30, "block_fee": 200, "max_fee": 1000}


class ParkingFeeTest(unittest.TestCase):
    # {"責務":{"ParkingFeeTest":"駐車料金の計算を試験する"},"処理":["料金・上限・日またぎ・不正入力を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_区切りごとの料金を足し上限額で止める(self):
        # {"責務":{"test_区切りごとの料金を足し上限額で止める":"区切りの数え方、切り上げ、上限額を確かめる"},"処理":["10 分は 1 区切り、60 分は 2 区切りになることを確かめる","0 分は 0 円になることを確かめる","長時間は上限額の 1000 円になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(parking_fee.parking_charge("09:00", "09:10", RATE), 200)
        self.assertEqual(parking_fee.parking_charge("09:00", "10:00", RATE), 400)
        self.assertEqual(parking_fee.parking_charge("09:00", "09:00", RATE), 0)
        self.assertEqual(parking_fee.parking_charge("09:00", "20:00", RATE), 1000)

    def test_日をまたぐ時は翌日として計算する(self):
        # {"責務":{"test_日をまたぐ時は翌日として計算する":"出庫が入庫より前の時に翌日として数えることを確かめる"},"処理":["23:30 から 00:30 の 60 分を入れる","2 区切りの 400 円になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(parking_fee.parking_charge("23:30", "00:30", RATE), 400)

    def test_不正な入力はValueErrorにする(self):
        # {"責務":{"test_不正な入力はValueErrorにする":"時刻の書式と料金表の不正を拒否することを確かめる"},"処理":["書式違いの時刻を拒否する","項目の過不足や負の値の料金表を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            parking_fee.parking_charge("9:00", "10:00", RATE)
        with self.assertRaises(ValueError):
            parking_fee.parking_charge("09:00", "24:00", RATE)
        with self.assertRaises(ValueError):
            parking_fee.parking_charge("09:00", "10:00", {"block_minutes": 30, "block_fee": 200})
        with self.assertRaises(ValueError):
            parking_fee.parking_charge("09:00", "10:00", {"block_minutes": 0, "block_fee": 200, "max_fee": 1000})
        with self.assertRaises(ValueError):
            parking_fee.parking_charge("09:00", "10:00", {"block_minutes": 30, "block_fee": -1, "max_fee": 1000})


if __name__ == "__main__":
    unittest.main()
