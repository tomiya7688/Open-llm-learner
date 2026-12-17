# compost_days（U5424）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"生ごみの堆肥の期間の計算と、拒否する入力を試験する"}}
import unittest

from compost_days import compost_days


class CompostDaysTest(unittest.TestCase):
    # {"責務":{"CompostDaysTest":"compost_days の日数、境目の温度、範囲外の拒否、結果の単位と表示を試験する"}}

    # 試験名: 代表的な室温で日数が決まる（25 度以上 30 日、15 度以上 45 日、それ未満 60 日）
    def test_typical_temperatures(self):
        self.assertEqual(compost_days(30)["days"], 30)
        self.assertEqual(compost_days(20)["days"], 45)
        self.assertEqual(compost_days(5)["days"], 60)

    # 試験名: 境目の温度（25、15 度ちょうどは上の区分、直下は下の区分）
    def test_boundaries(self):
        self.assertEqual(compost_days(25)["days"], 30)
        self.assertEqual(compost_days(24.9)["days"], 45)
        self.assertEqual(compost_days(15)["days"], 45)
        self.assertEqual(compost_days(14.9)["days"], 60)

    # 試験名: 範囲の下限と上限（−10 度と 45 度）でも計算できる
    def test_range_ends(self):
        self.assertEqual(compost_days(-10)["days"], 60)
        self.assertEqual(compost_days(45)["days"], 30)

    # 試験名: 範囲外の室温は ValueError
    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            compost_days(-10.1)
        with self.assertRaises(ValueError):
            compost_days(45.1)

    # 試験名: 数値でない入力（bool、文字列、NaN）は ValueError
    def test_rejects_non_numeric(self):
        with self.assertRaises(ValueError):
            compost_days(True)
        with self.assertRaises(ValueError):
            compost_days("20")
        with self.assertRaises(ValueError):
            compost_days(float("nan"))

    # 試験名: 結果の単位（日）と表示の形
    def test_unit_and_text(self):
        result = compost_days(30)
        self.assertEqual(result["unit"], "日")
        self.assertIsInstance(result["days"], int)
        self.assertEqual(result["text"], "堆肥ができるまで 30 日です")


if __name__ == "__main__":
    unittest.main()
