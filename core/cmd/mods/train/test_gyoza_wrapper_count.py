# gyoza_wrapper_count（U5525）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"人数と一人の個数から皮の枚数を求める関数の計算結果、拒否する入力、結果の型と表示を試験する"}}
import unittest

from gyoza_wrapper_count import gyoza_wrapper_count


class GyozaWrapperCountTest(unittest.TestCase):
    # {"責務":{"GyozaWrapperCountTest":"gyoza_wrapper_count の計算結果、拒否する入力、結果の型と表示を試験する"}}

    # 試験名: 代表的な値で 人数 × 一人の個数 × 1.05 を切り上げた枚数になる
    def test_representative_values(self):
        # 4 人 × 5 個 × 1.05 = 21 枚（ちょうど）
        self.assertEqual(gyoza_wrapper_count(4, 5)["値"], 21)
        # 1 人 × 1 個 × 1.05 = 1.05 なので切り上げて 2 枚
        self.assertEqual(gyoza_wrapper_count(1, 1)["値"], 2)
        # 10 人 × 10 個 × 1.05 = 105 枚（ちょうど）
        self.assertEqual(gyoza_wrapper_count(10, 10)["値"], 105)
        # 3 人 × 7 個 × 1.05 = 22.05 なので切り上げて 23 枚
        self.assertEqual(gyoza_wrapper_count(3, 7)["値"], 23)
        # 最大の 100 人 × 50 個 × 1.05 = 5250 枚（ちょうど）
        self.assertEqual(gyoza_wrapper_count(100, 50)["値"], 5250)

    # 試験名: 負の値や範囲外の入力は ValueError にする
    def test_rejects_negative_and_out_of_range(self):
        with self.assertRaises(ValueError):
            gyoza_wrapper_count(-1, 5)
        with self.assertRaises(ValueError):
            gyoza_wrapper_count(0, 5)
        with self.assertRaises(ValueError):
            gyoza_wrapper_count(101, 5)
        with self.assertRaises(ValueError):
            gyoza_wrapper_count(4, 0)
        with self.assertRaises(ValueError):
            gyoza_wrapper_count(4, 51)
        # 人数と個数は整数だけ受け付ける（小数を拒否する）
        with self.assertRaises(ValueError):
            gyoza_wrapper_count(4.5, 5)
        # 数値でない入力（文字列と bool）も拒否する
        with self.assertRaises(ValueError):
            gyoza_wrapper_count("4", 5)
        with self.assertRaises(ValueError):
            gyoza_wrapper_count(4, True)

    # 試験名: 結果の単位と表示の形を確かめる
    def test_unit_and_display(self):
        result = gyoza_wrapper_count(4, 5)
        # 結果は辞書で、値は int、単位は枚
        self.assertIsInstance(result, dict)
        self.assertIsInstance(result["値"], int)
        self.assertEqual(result["単位"], "枚")
        # 表示は枚数と単位の文字列
        self.assertEqual(result["表示"], "21 枚")


if __name__ == "__main__":
    unittest.main()
