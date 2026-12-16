#!/usr/bin/env python3
# 写真の撮影日順（U4308）の試験: 撮影日の順に並べ、同じ日付は名前順にすることと、不正な入力で ValueError になること。
# {"責務":{"PhotoOrderTest":"photo_order.order_by_date が撮影日の順と名前順を返し、不正な入力を ValueError にすることを確かめる"},
#  "処理":["撮影日の順を確かめる","同じ日付は名前順になることを確かめる","不正な入力を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import photo_order  # noqa: E402


class PhotoOrderTest(unittest.TestCase):
    # {"責務":{"PhotoOrderTest":"写真の並べ替えの試験"},"処理":["返り値と例外を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_同じ日付は名前順にして返す(self):
        photos = [("c.jpg", "2026-05-01"), ("b.jpg", "2026-04-01"), ("a.jpg", "2026-04-01")]
        self.assertEqual(
            photo_order.order_by_date(photos),
            [("a.jpg", "2026-04-01"), ("b.jpg", "2026-04-01"), ("c.jpg", "2026-05-01")],
        )

    def test_撮影日の順に並べる_年をまたぐ(self):
        photos = [("x", "2027-01-01"), ("y", "2026-12-31")]
        self.assertEqual(photo_order.order_by_date(photos), [("y", "2026-12-31"), ("x", "2027-01-01")])

    def test_空の一覧は空を返す(self):
        self.assertEqual(photo_order.order_by_date([]), [])

    def test_不正な入力はValueErrorにする(self):
        with self.assertRaises(ValueError):
            photo_order.order_by_date("a.jpg")
        with self.assertRaises(ValueError):
            photo_order.order_by_date([("a.jpg",)])
        with self.assertRaises(ValueError):
            photo_order.order_by_date([(1, "2026-04-01")])
        with self.assertRaises(ValueError):
            photo_order.order_by_date([("a.jpg", "2026-02-30")])
        with self.assertRaises(ValueError):
            photo_order.order_by_date([("a.jpg", "2026/04/01")])


if __name__ == "__main__":
    unittest.main()
