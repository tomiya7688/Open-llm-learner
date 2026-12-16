# gear_ratio（U4608）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"ギア比の計算と、歯数の検査を試験する"}}
import unittest

from gear_ratio import gear_ratio_value


class GearRatioValueTest(unittest.TestCase):
    # {"責務":{"GearRatioValueTest":"gear_ratio_value の計算結果と拒否する入力を試験する"}}

    # 試験名: 前を後ろで割り、小数第二位に丸める
    def test_divides_front_by_rear_and_rounds(self):
        # 48 / 16 = 3.0、42 / 17 = 2.4705... は小数第二位で 2.47
        self.assertEqual(gear_ratio_value(48, 16), 3.0)
        self.assertEqual(gear_ratio_value(42, 17), 2.47)

    # 歯数が 1 未満、または整数でない時は拒否する
    def test_rejects_invalid_teeth(self):
        with self.assertRaises(ValueError):
            gear_ratio_value(0, 16)
        with self.assertRaises(ValueError):
            gear_ratio_value(48, -1)
        with self.assertRaises(ValueError):
            gear_ratio_value(48.0, 16)
        with self.assertRaises(ValueError):
            gear_ratio_value(True, 16)


if __name__ == "__main__":
    unittest.main()
