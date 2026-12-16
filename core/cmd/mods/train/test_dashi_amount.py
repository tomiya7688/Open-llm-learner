# dashi_amount（U4609）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"出汁の量の計算と、範囲外の入力の拒否を試験する"}}
import unittest

from dashi_amount import dashi_ml


class DashiMlTest(unittest.TestCase):
    # {"責務":{"DashiMlTest":"dashi_ml の計算結果と拒否する入力を試験する"}}

    # 試験名: 人数と一人あたりの量の積を割合で分けて返す
    def test_splits_total_by_percent(self):
        # 3 人 × 400 ml = 1200 ml。素材 10 % は 120、水は 1080
        result = dashi_ml(3, 400, 10)
        self.assertEqual(result, {"水の量": 1080.0, "素材の量": 120.0})

    # 割合が 0 以下、100 以上、人数が 1 未満の時は拒否する
    def test_rejects_out_of_range_inputs(self):
        with self.assertRaises(ValueError):
            dashi_ml(0, 400, 10)
        with self.assertRaises(ValueError):
            dashi_ml(3, 400, 0)
        with self.assertRaises(ValueError):
            dashi_ml(3, 400, 100)
        with self.assertRaises(ValueError):
            dashi_ml(3, -400, 10)


if __name__ == "__main__":
    unittest.main()
