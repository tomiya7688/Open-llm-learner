#!/usr/bin/env python3
# 検針の使用量（U4213）の試験。前回との差の計算、数値の巻き戻りの検出、入力の拒否を確かめる。
# {"責務":{"MeterReadLogTest":"使用量の差・巻き戻り・入力の検査を確かめる"},
#  "処理":["増えた期間の使用量が差になることを見る","減った期間が巻き戻りとして印が付くことを見る","不正な入力を ValueError で拒否することを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meter_read_log  # noqa: E402


class MeterReadLogTest(unittest.TestCase):
    # {"責務":{"MeterReadLogTest":"検針の試験をまとめる"},"処理":[],"引数":[],"戻り値":[]}

    # {"責務":{"test_前回との差を使用量にし数値の巻き戻りを見つける":"増えた期間は差を使用量にし、減った期間は巻き戻りの印を付けることを確かめる"},
    #  "処理":["増加と減少を含む検針の組を渡す","各期間の使用量と巻き戻りの印を見る"],"引数":[],"戻り値":[]}
    def test_前回との差を使用量にし数値の巻き戻りを見つける(self):
        rows = meter_read_log.usage_between([
            ["2026-11-01", 1000],
            ["2026-12-01", 1250.5],
            ["2026-12-15", 1200],
        ])
        self.assertEqual(rows, [
            {"from": "2026-11-01", "to": "2026-12-01", "usage": 250.5, "rollback": False},
            {"from": "2026-12-01", "to": "2026-12-15", "usage": None, "rollback": True},
        ])

    # {"責務":{"test_検針が一件以下なら期間は無い":"組が一件以下の場合に空の一覧を返すことを確かめる"},
    #  "処理":["空の一覧と一件の組を渡す","空の一覧が返ることを見る"],"引数":[],"戻り値":[]}
    def test_検針が一件以下なら期間は無い(self):
        self.assertEqual(meter_read_log.usage_between([]), [])
        self.assertEqual(meter_read_log.usage_between([("2026-12-01", 10)]), [])

    # {"責務":{"test_不正な入力を拒否する":"日付の順・形式・負の値・bool などを ValueError にすることを確かめる"},
    #  "処理":["各の不正な入力を渡す","ValueError が出ることを見る"],"引数":[],"戻り値":[]}
    def test_不正な入力を拒否する(self):
        with self.assertRaises(ValueError):
            meter_read_log.usage_between([["2026-12-01", 10], ["2026-11-01", 20]])
        with self.assertRaises(ValueError):
            meter_read_log.usage_between([["2026-12-01", 10], ["2026-12-01", 20]])
        with self.assertRaises(ValueError):
            meter_read_log.usage_between([["2026/12/01", 10], ["2026-12-02", 20]])
        with self.assertRaises(ValueError):
            meter_read_log.usage_between([["2026-12-01", -1], ["2026-12-02", 20]])
        with self.assertRaises(ValueError):
            meter_read_log.usage_between([["2026-12-01", True], ["2026-12-02", 20]])
        with self.assertRaises(ValueError):
            meter_read_log.usage_between([["2026-12-01", float("nan")], ["2026-12-02", 20]])
        with self.assertRaises(ValueError):
            meter_read_log.usage_between([["2026-12-01"]])
        with self.assertRaises(ValueError):
            meter_read_log.usage_between("2026-12-01")


if __name__ == "__main__":
    unittest.main()
