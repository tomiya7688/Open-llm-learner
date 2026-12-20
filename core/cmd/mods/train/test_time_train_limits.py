# time_train_limits.check_limits の試験（Issue #141）。正常系、steps の範囲外、lr の範囲外、steps が整数でない場合を確かめる。
# {"責務":{"TimeTrainLimitsTest":"推論時学習の上限検査の正常系と異常系を確かめる"},
#  "処理":["正常な値で (steps, lr) が返ることを確かめる","範囲外の steps・lr で ValueError、非数で TypeError になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}

import unittest

from time_train_limits import check_limits


class TimeTrainLimitsTest(unittest.TestCase):
    # 正常な steps と lr は、そのままの組として返ることを確かめる
    def test_valid_values_are_returned(self):
        self.assertEqual(check_limits(10, 1e-3), (10, 1e-3))
        self.assertEqual(check_limits(0, 1e-2), (0, 1e-2))
        self.assertEqual(check_limits(64, 0.5, max_steps=64, max_lr=1.0), (64, 0.5))

    # steps が 0 未満・上限超えのときは ValueError になることを確かめる
    def test_steps_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            check_limits(-1, 1e-3)
        with self.assertRaises(ValueError):
            check_limits(65, 1e-3)

    # lr が 0 以下・上限超え・NaN のときは ValueError になることを確かめる
    def test_lr_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            check_limits(10, 0)
        with self.assertRaises(ValueError):
            check_limits(10, -1e-3)
        with self.assertRaises(ValueError):
            check_limits(10, 1e-2 * 1.01)
        with self.assertRaises(ValueError):
            check_limits(10, float("nan"))

    # steps が整数でない・bool のときは TypeError になることを確かめる
    def test_non_int_steps_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_limits(1.5, 1e-3)
        with self.assertRaises(TypeError):
            check_limits("3", 1e-3)
        with self.assertRaises(TypeError):
            check_limits(True, 1e-3)


if __name__ == "__main__":
    unittest.main()
