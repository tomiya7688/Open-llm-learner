# sourdough_feed（U5023）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"酵母の継ぎ足しの粉と水の量を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from sourdough_feed import sourdough_feed


class SourdoughFeedTest(unittest.TestCase):
    # {"責務":{"SourdoughFeedTest":"sourdough_feed の計算結果、室温による倍率、単位と表示の形、拒否する入力を試験する"}}

    # 試験名: 粉と水は種の重さと仕込みの量から求め、室温で割合を変える
    def test_formula_with_typical_values(self):
        # 室温 25 度以上は倍率 1.0。種 50 g、仕込み 1000 g なら粉と水は 50 g
        self.assertEqual(sourdough_feed(50, 25, 1000), {"粉_g": 50.0, "水_g": 50.0})
        # 室温 20 度は倍率 0.5。種 50 g なら 25 g
        self.assertEqual(sourdough_feed(50, 20, 1000), {"粉_g": 25.0, "水_g": 25.0})
        # 室温 10 度は倍率 0.25。種 80 g なら 20 g
        self.assertEqual(sourdough_feed(80, 10, 1000), {"粉_g": 20.0, "水_g": 20.0})

    # 試験名: 粉と水の合計が仕込みの量の半分を超えないよう上限で抑える
    def test_capped_by_batch_size(self):
        # 種 400 g、室温 30 度、仕込み 500 g なら、種 × 1.0 = 400 は上限 250 に抑えられる
        self.assertEqual(sourdough_feed(400, 30, 500), {"粉_g": 250.0, "水_g": 250.0})

    # 試験名: 結果は小数第一位に四捨五入して返す
    def test_rounds_to_one_decimal(self):
        # 種 33.33 g、室温 20 度（0.5 倍）なら 16.665 は 16.7
        self.assertEqual(sourdough_feed(33.33, 20, 1000), {"粉_g": 16.7, "水_g": 16.7})

    # 試験名: 負の値、0 以下、範囲外の入力は ValueError にする
    def test_rejects_negative_or_out_of_range(self):
        with self.assertRaises(ValueError):
            sourdough_feed(-50, 25, 1000)
        with self.assertRaises(ValueError):
            sourdough_feed(0, 25, 1000)
        with self.assertRaises(ValueError):
            sourdough_feed(50, 60, 1000)
        with self.assertRaises(ValueError):
            sourdough_feed(50, 25, -1000)

    # 試験名: 種が仕込みの量を超える入力、数値でない入力、有限でない入力は ValueError にする
    def test_rejects_starter_over_batch_or_non_numeric(self):
        with self.assertRaises(ValueError):
            sourdough_feed(1200, 25, 1000)
        with self.assertRaises(ValueError):
            sourdough_feed("50", 25, 1000)
        with self.assertRaises(ValueError):
            sourdough_feed(True, 25, 1000)
        with self.assertRaises(ValueError):
            sourdough_feed(50, float("nan"), 1000)

    # 試験名: 結果は粉と水の二つの項目（グラム）を持つ辞書で返す
    def test_result_is_gram_dict(self):
        result = sourdough_feed(50, 25, 1000)
        self.assertEqual(set(result.keys()), {"粉_g", "水_g"})
        self.assertIsInstance(result["粉_g"], float)


if __name__ == "__main__":
    unittest.main()
