# tea_steep_time（U5212）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"紅茶の蒸らし時間を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from tea_steep_time import tea_steep_time


class TeaSteepTimeTest(unittest.TestCase):
    # {"責務":{"TeaSteepTimeTest":"tea_steep_time の計算、単位、拒否する入力を試験する"}}

    # 試験名: 90 度以上の湯では茶葉の基準秒数がそのまま出る
    def test_base_seconds_at_reference_temperature(self):
        self.assertEqual(tea_steep_time("ダージリン", 90)["秒"], 180)
        self.assertEqual(tea_steep_time("アッサム", 100)["秒"], 240)
        self.assertEqual(tea_steep_time("ほうじ茶", 95)["秒"], 20)

    # 試験名: 湯温が 90 度より低い分だけ秒数を足す
    def test_adds_seconds_for_lower_temperature(self):
        # ダージリン 80 度は 10 度低いので 20 秒足す
        self.assertEqual(tea_steep_time("ダージリン", 80)["秒"], 200)
        # アッサム 85 度は 5 度低いので 10 秒足す
        self.assertEqual(tea_steep_time("アッサム", 85)["秒"], 250)

    # 試験名: 結果の単位と表示の形（辞書）を確かめる
    def test_returns_unit_and_shape(self):
        self.assertEqual(tea_steep_time("ほうじ茶", 90), {"秒": 20, "単位": "秒"})

    # 試験名: 未知の茶葉、範囲外の湯温は ValueError にする
    def test_rejects_unknown_tea_and_bad_temperature(self):
        with self.assertRaises(ValueError):
            tea_steep_time("緑茶", 90)
        with self.assertRaises(ValueError):
            tea_steep_time("ダージリン", -1)
        with self.assertRaises(ValueError):
            tea_steep_time("ダージリン", 101)

    # 試験名: 数値でない湯温や有限でない湯温は ValueError にする
    def test_rejects_non_numeric_temperature(self):
        with self.assertRaises(ValueError):
            tea_steep_time("ダージリン", "90")
        with self.assertRaises(ValueError):
            tea_steep_time("ダージリン", True)
        with self.assertRaises(ValueError):
            tea_steep_time("ダージリン", float("nan"))


if __name__ == "__main__":
    unittest.main()
