# ペットの体重の増減（U4220）の試験。pet_weight_trend.weight_trend の差・符号と不正入力の拒否を確かめる。
# 外部接続は使わない。
# {"責務":{"module":"weight_trend の差・符号と ValueError による拒否を試験する"},
#  "処理":["前回との差の符号を付けて返すことを確かめる","不正な日付・体重・日付の順序を ValueError で拒否することを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest

from pet_weight_trend import weight_trend


# {"責務":{"WeightTrendTest":"ペットの体重の増減の正常系と不正入力を試験する"},
#  "フィールド":{},
#  "処理":["前回との差の符号を付けて返す","先頭行は差と符号を持たない","不正な入力を ValueError にする"]}
class WeightTrendTest(unittest.TestCase):
    # 前回との差の符号を付けて返す
    def test_前回との差の符号を付けて返す(self):
        rows = [("2026-01-01", 4.0), ("2026-02-01", 4.5), ("2026-03-01", 4.5), ("2026-04-01", 4.2)]
        result = weight_trend(rows)
        self.assertEqual(
            [r["sign"] for r in result],
            [None, "+", "0", "-"],
        )
        self.assertEqual(result[1]["diff"], 0.5)
        self.assertAlmostEqual(result[3]["diff"], -0.3)

    # 先頭行は差と符号を持たない
    def test_先頭行は差と符号を持たない(self):
        result = weight_trend([("2026-01-01", 3)])
        self.assertEqual(
            result,
            [{"date": "2026-01-01", "weight": 3.0, "diff": None, "sign": None}],
        )

    # 空の列は空の結果を返す
    def test_空の列は空を返す(self):
        self.assertEqual(weight_trend([]), [])

    # 不正な入力を ValueError で拒否する
    def test_不正な入力を拒否する(self):
        with self.assertRaises(ValueError):
            weight_trend([("2026-02-30", 3)])
        with self.assertRaises(ValueError):
            weight_trend([("2026-01-01", 0)])
        with self.assertRaises(ValueError):
            weight_trend([("2026-01-01", float("inf"))])
        with self.assertRaises(ValueError):
            weight_trend([("2026-01-01", True)])
        with self.assertRaises(ValueError):
            weight_trend([("2026-02-01", 3), ("2026-01-01", 3)])
        with self.assertRaises(ValueError):
            weight_trend([("2026-01-01", 3), ("2026-01-01", 3)])


if __name__ == "__main__":
    unittest.main()
