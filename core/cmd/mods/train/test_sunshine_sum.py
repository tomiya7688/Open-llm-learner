# sunshine_sum（U4514）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"日照時間の合計と拒否する入力を試験する"}}
import unittest

from sunshine_sum import sunshine_hours


class SunshineSumTest(unittest.TestCase):
    # {"責務":{"SunshineSumTest":"sunshine_hours の計算結果と拒否する入力を試験する"}}

    # 試験名: 合計の分を時間と分に分けて返す
    def test_splits_total_into_hours_and_minutes(self):
        # 45 + 130 + 20 = 195 分は 3 時間 15 分
        self.assertEqual(sunshine_hours([45, 130, 20]), {"時間": 3, "分": 15})

    # 空の一覧は 0 時間 0 分とする
    def test_empty_list_is_zero(self):
        self.assertEqual(sunshine_hours([]), {"時間": 0, "分": 0})

    # 負の値、整数でない値、一覧でない入力は拒否する
    def test_rejects_bad_values(self):
        for bad in ([10, -5], [1.5], [True], ["60"], 60):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    sunshine_hours(bad)
