# tea_brew（U4720）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"煎茶の湯量と湯温の計算結果と拒否する入力を試験する"}}
import unittest

from tea_brew import tea_brew_plan


class TeaBrewPlanTest(unittest.TestCase):
    # {"責務":{"TeaBrewPlanTest":"tea_brew_plan の計算結果と拒否する入力を試験する"}}

    # 試験名: 茶葉の量と茶の種類の表から、湯の量と湯温を返す
    def test_water_and_temperature_from_table(self):
        # 煎茶 5 グラムは 25 ミリリットル掛ける 5 で 125 ミリリットル、湯温は 80 度
        self.assertEqual(tea_brew_plan(5, "煎茶"), {"湯の量_ml": 125, "湯温_度": 80})
        # 玉露は低い湯温
        self.assertEqual(tea_brew_plan(5, "玉露"), {"湯の量_ml": 100, "湯温_度": 50})
        # 番茶は高い湯温
        self.assertEqual(tea_brew_plan(5, "番茶"), {"湯の量_ml": 150, "湯温_度": 95})

    # 茶葉の量が 0 以下、100 より大きい、または数値でない時は拒否する
    def test_rejects_leaf_out_of_range(self):
        with self.assertRaises(ValueError):
            tea_brew_plan(0, "煎茶")
        with self.assertRaises(ValueError):
            tea_brew_plan(101, "煎茶")
        with self.assertRaises(ValueError):
            tea_brew_plan("5", "煎茶")
        with self.assertRaises(ValueError):
            tea_brew_plan(float("nan"), "煎茶")

    # 表にない茶の種類は拒否する
    def test_rejects_unknown_tea_type(self):
        with self.assertRaises(ValueError):
            tea_brew_plan(5, "紅茶")


if __name__ == "__main__":
    unittest.main()
