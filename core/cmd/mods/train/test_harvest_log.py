# 収穫の作物別合計（U4216）の試験。harvest_log.harvest_by_crop の正常系と不正入力を確かめる。
# 外部接続は使わない。
# {"責務":{"module":"harvest_by_crop の集計結果と ValueError による拒否を試験する"},
#  "処理":["作物ごとの量と回数を返すことを確かめる","不正な量・日付・行の形を ValueError で拒否することを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest

from harvest_log import harvest_by_crop


# {"責務":{"HarvestByCropTest":"収穫の作物別合計の正常系と不正入力を試験する"},
#  "フィールド":{},
#  "処理":["作物ごとの量と回数を返す","初出順を保つ","空の入力を空の結果にする","不正な入力を ValueError にする"]}
class HarvestByCropTest(unittest.TestCase):
    # 作物ごとの量と回数を返す
    def test_作物ごとの量と回数を返す(self):
        rows = [
            ("トマト", 1.5, "2026-08-01"),
            ("きゅうり", 2, "2026-08-01"),
            ("トマト", 0.5, "2026-08-03"),
        ]
        result = harvest_by_crop(rows)
        # 初出順に並ぶ
        self.assertEqual(
            result,
            [
                {"crop": "トマト", "total": 2.0, "count": 2},
                {"crop": "きゅうり", "total": 2.0, "count": 1},
            ],
        )

    # 空の一覧は空の結果を返す
    def test_空の一覧は空の結果を返す(self):
        self.assertEqual(harvest_by_crop([]), [])

    # 不正な量を ValueError で拒否する
    def test_不正な量を拒否する(self):
        for bad in [-1, True, float("nan"), "3", None]:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    harvest_by_crop([("トマト", bad, "2026-08-01")])

    # 実在しない日付や形式違いを ValueError で拒否する
    def test_不正な日付を拒否する(self):
        for bad in ["2026-02-30", "2026/08/01", 20260801]:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    harvest_by_crop([("トマト", 1, bad)])

    # 行の形や作物名が不正なら ValueError にする
    def test_行の形が不正なら拒否する(self):
        with self.assertRaises(ValueError):
            harvest_by_crop([("トマト", 1)])
        with self.assertRaises(ValueError):
            harvest_by_crop([("", 1, "2026-08-01")])
        with self.assertRaises(ValueError):
            harvest_by_crop("トマト")


if __name__ == "__main__":
    unittest.main()
