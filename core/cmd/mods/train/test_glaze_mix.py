# glaze_mix（U4718）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"釉薬の調合の計算結果と拒否する入力を試験する"}}
import unittest

from glaze_mix import glaze_amounts


class GlazeAmountsTest(unittest.TestCase):
    # {"責務":{"GlazeAmountsTest":"glaze_amounts の計算結果と拒否する入力を試験する"}}

    # 試験名: 釉薬の割合と作る量から、材料の重さを割合どおりに返す
    def test_amounts_follow_ratio(self):
        # 50:30:20 の割合を 1000 グラムに配分すると 500・300・200 グラム
        result = glaze_amounts({"長石": 50, "石灰石": 30, "珪石": 20}, 1000)
        self.assertEqual(result, {"長石": 500.0, "石灰石": 300.0, "珪石": 200.0})

    # 割合が百分率でなくても、比が同じなら同じ結果になる
    def test_relative_ratio_gives_same_result(self):
        a = glaze_amounts({"長石": 1, "石灰石": 1}, 100)
        b = glaze_amounts({"長石": 50, "石灰石": 50}, 100)
        self.assertEqual(a, b)
        self.assertEqual(a, {"長石": 50.0, "石灰石": 50.0})

    # 割合が空、材料名や割合や作る量が不正な時は拒否する
    def test_rejects_invalid_input(self):
        with self.assertRaises(ValueError):
            glaze_amounts({}, 100)
        with self.assertRaises(ValueError):
            glaze_amounts({"長石": 0}, 100)
        with self.assertRaises(ValueError):
            glaze_amounts({"": 10}, 100)
        with self.assertRaises(ValueError):
            glaze_amounts({"長石": "10"}, 100)
        with self.assertRaises(ValueError):
            glaze_amounts({"長石": 10}, 0)
        with self.assertRaises(ValueError):
            glaze_amounts({"長石": 10}, float("inf"))


if __name__ == "__main__":
    unittest.main()
