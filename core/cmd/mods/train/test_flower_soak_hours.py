# flower_soak_hours（U4803）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"花の水揚げ時間の基本値、乾いた切り口の加算、拒否する入力を試験する"}}
import unittest

from flower_soak_hours import flower_soak_hours


class FlowerSoakHoursTest(unittest.TestCase):
    # {"責務":{"FlowerSoakHoursTest":"flower_soak_hours の基本値と拒否する入力を試験する"}}

    # 試験名: 種類ごとの基本の時間を返す（切り口が濡れている時）
    def test_returns_base_hours_for_each_kind(self):
        # 切り口が濡れている時は、表の値そのままになる
        self.assertEqual(flower_soak_hours("バラ", False), 4)
        self.assertEqual(flower_soak_hours("キク", False), 2)
        self.assertEqual(flower_soak_hours("チューリップ", False), 1)

    # 試験名: 切り口が乾いている時は一時間を加える
    def test_dry_cut_adds_one_hour(self):
        # 同じ種類でも、乾いていれば一時間長くなる
        self.assertEqual(flower_soak_hours("バラ", True), 5)
        self.assertEqual(flower_soak_hours("ユリ", True), 4)

    # 試験名: 未知の種類は拒否する
    def test_rejects_unknown_kind(self):
        # 表に無い種類は推測せずに拒否する
        with self.assertRaises(ValueError):
            flower_soak_hours("ひまわり", False)
        # 種類が文字列でない時も拒否する
        with self.assertRaises(ValueError):
            flower_soak_hours(None, False)

    # 試験名: 切り口の状態が真偽値でない時は拒否する
    def test_rejects_non_bool_dry_cut(self):
        # 数値の 1 は真偽値として扱わない
        with self.assertRaises(ValueError):
            flower_soak_hours("バラ", 1)


if __name__ == "__main__":
    unittest.main()
