# body_temp_gap（U4604）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"体温と平熱の差と段階を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from body_temp_gap import temp_gap_from_normal


class TempGapFromNormalTest(unittest.TestCase):
    # {"責務":{"TempGapFromNormalTest":"temp_gap_from_normal の計算結果、段階、拒否する入力を試験する"}}

    # 試験名: 平熱との差を符号付きで返し、段階を分ける
    def test_signed_gap_and_stages(self):
        # 体温 36.5、平熱 36.5 は差 0.0 で平熱の範囲内
        self.assertEqual(temp_gap_from_normal(36.5, 36.5), {"差": 0.0, "段階": "平熱の範囲内"})
        # 平熱より低い時は差が負の値になり、平熱の範囲内
        self.assertEqual(temp_gap_from_normal(36.0, 36.5), {"差": -0.5, "段階": "平熱の範囲内"})
        # 平熱より 1.0 高く、体温 37.5 は微熱
        self.assertEqual(temp_gap_from_normal(37.5, 36.5), {"差": 1.0, "段階": "微熱"})
        # 体温 38.2 は高熱
        self.assertEqual(temp_gap_from_normal(38.2, 36.5), {"差": 1.7, "段階": "高熱"})

    # 体温が 30 未満、45 を超える、数値でない、bool の時は ValueError
    def test_rejects_body_temp_out_of_range(self):
        with self.assertRaises(ValueError):
            temp_gap_from_normal(29.9, 36.5)
        with self.assertRaises(ValueError):
            temp_gap_from_normal(45.1, 36.5)
        with self.assertRaises(ValueError):
            temp_gap_from_normal("37", 36.5)
        with self.assertRaises(ValueError):
            temp_gap_from_normal(True, 36.5)


if __name__ == "__main__":
    unittest.main()
