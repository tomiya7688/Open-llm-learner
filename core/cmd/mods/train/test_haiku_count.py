#!/usr/bin/env python3
# 俳句の音数の確認（haiku_count）の試験。
# {"責務":{"HaikuCountTest":"check_575 が音数と五七五の判定を正しく返すことを確かめる"},
#  "処理":["拗音と促音を一音と数えることを確かめる","五七五の判定を確かめる","不正な入力を ValueError にすることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import haiku_count  # noqa: E402


class HaikuCountTest(unittest.TestCase):
    # {"責務":{"HaikuCountTest":"俳句の音数の確認の試験"},"処理":["音数と判定を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_拗音と促音を一音と数える(self):
        # {"責務":{"test_拗音と促音を一音と数える":"拗音（きゃ）と促音（っ）を一音と数えることを確かめる"},"処理":["拗音を含む句と促音を含む句の音数を見る"],"引数":[],"戻り値":[],"副作用":{}}
        # 「きゃ」は一音、「きょうがっこう」は六音（きょ・う・が・っ・こ・う）
        result = haiku_count.check_575(["きゃく", "きょうがっこう", "いきました"])
        self.assertEqual(result["音数"], [2, 6, 5])

    def test_五七五かを判定する(self):
        # {"責務":{"test_五七五かを判定する":"五七五の句は True、そうでない句は False になることを確かめる"},"処理":["五七五の句と崩れた句を比べる"],"引数":[],"戻り値":[],"副作用":{}}
        ok = haiku_count.check_575(["はるのうみ", "ひねもすのたり", "のたりかな"])
        self.assertEqual(ok, {"音数": [5, 7, 5], "五七五": True})
        ng = haiku_count.check_575(["はるのうみ", "ひねもすのたり", "のたりかなあ"])
        self.assertFalse(ng["五七五"])

    def test_不正な入力は例外にする(self):
        # {"責務":{"test_不正な入力は例外にする":"句の数・空・仮名以外の入力が ValueError になることを確かめる"},"処理":["各種の不正な入力を与える"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            haiku_count.check_575(["はるのうみ", "ひねもすのたり"])
        with self.assertRaises(ValueError):
            haiku_count.check_575(["はるのうみ", "", "のたりかな"])
        with self.assertRaises(ValueError):
            haiku_count.check_575(["はるのうみ", "ひねもすのたりA", "のたりかな"])
        with self.assertRaises(ValueError):
            haiku_count.check_575(["はるのうみ", "ひねもすのたりカ", "のたりかな"])


if __name__ == "__main__":
    unittest.main()
