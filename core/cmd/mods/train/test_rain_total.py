# rain_total（U4512）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"雨量の合計と最大の計算と拒否する入力を試験する"}}
import unittest

from rain_total import rain_total_mm


class RainTotalTest(unittest.TestCase):
    # {"責務":{"RainTotalTest":"rain_total_mm の計算結果と拒否する入力を試験する"}}

    # 試験名: 合計と最大を辞書で返す
    def test_returns_total_and_max(self):
        result = rain_total_mm([0, 2.5, 10, 0.5])
        self.assertEqual(result, {"合計": 13.0, "最大": 10.0})

    # 試験名: 空の一覧は ValueError にする
    def test_empty_list_raises(self):
        with self.assertRaises(ValueError):
            rain_total_mm([])

    # 負の値、数値でない値、一覧でない入力は拒否する
    def test_rejects_bad_values(self):
        for bad in ([1, -0.1], [1, "2"], [1, True], [float("nan")], "12"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    rain_total_mm(bad)
