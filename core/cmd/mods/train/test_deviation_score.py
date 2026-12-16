#!/usr/bin/env python3
# 偏差値の試験（U4406）。平均と標準偏差からの換算、同点の時の 50、不正な入力の ValueError を確かめる。
# {"責務":{"DeviationScoreTest":"deviation_value の振る舞いを確かめる"},
#  "処理":["同点なら 50 を返すことを確かめる","平均と母集団の標準偏差からの換算と小数第1位の丸めを確かめる","不正な入力で ValueError になることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deviation_score  # noqa: E402


class DeviationScoreTest(unittest.TestCase):
    # {"責務":{"DeviationScoreTest":"偏差値の計算を試験する"},"処理":["同点・換算・不正入力を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_全員が同じ点数なら偏差値は50(self):
        # {"責務":{"test_全員が同じ点数なら偏差値は50":"同点の一覧が全て 50.0 になることを確かめる"},"処理":["同じ点数の一覧を入れる","全てが 50.0 であることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(deviation_score.deviation_value([70, 70, 70]), [50.0, 50.0, 50.0])
        self.assertEqual(deviation_score.deviation_value([0.1, 0.1, 0.1]), [50.0, 50.0, 50.0])

    def test_平均と標準偏差から偏差値を出し小数第1位に丸める(self):
        # {"責務":{"test_平均と標準偏差から偏差値を出し小数第1位に丸める":"換算と丸めを確かめる"},"処理":["40・50・60 の換算値を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        # 平均 50、母集団の標準偏差 √(200/3) ≒ 8.165 なので、40 は約 37.75、60 は約 62.25
        result = deviation_score.deviation_value([40, 50, 60])
        self.assertEqual(result, [37.8, 50.0, 62.2])

    def test_不正な入力はValueErrorにする(self):
        # {"責務":{"test_不正な入力はValueErrorにする":"空・非数・bool・非有限の入力を拒否することを確かめる"},"処理":["空の一覧を拒否する","文字列・bool・nan を拒否する","一覧でない入力を拒否する"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            deviation_score.deviation_value([])
        with self.assertRaises(ValueError):
            deviation_score.deviation_value([10, "80"])
        with self.assertRaises(ValueError):
            deviation_score.deviation_value([10, True])
        with self.assertRaises(ValueError):
            deviation_score.deviation_value([10, float("nan")])
        with self.assertRaises(ValueError):
            deviation_score.deviation_value(70)


if __name__ == "__main__":
    unittest.main()
