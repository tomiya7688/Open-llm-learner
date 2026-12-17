# neo_unit_cost の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_unit_cost import unit_cost


# {"責務":{"UnitCostTest":"unit_cost の 1 歩の時間と歩数、範囲外・型違い・0 の時間の扱いを確かめる"},
#  "処理":["正常な量で 1 歩の時間と 1 日の歩数が出ることを確かめる","丸めと切り捨てを確かめる","0 の量・範囲外の分数・型違い・帯域 0 が例外になることを確かめる"]}
class UnitCostTest(unittest.TestCase):
    # 正常: 1000 バイト ÷ 1000 B/s + 0.5 秒 = 1.5 秒、1 日 1440 分なら 57600 歩
    def test_normal_values(self):
        result = unit_cost(1000, 1000.0, 0.5, 1440)
        self.assertEqual(result, {"step_seconds": 1.5, "steps_per_day": 57600})

    # 正常: 1 歩の時間は小数第 4 位に丸め、歩数は切り捨てる（60 ÷ 0.3333 = 180.01… → 180）
    def test_rounding_and_floor(self):
        result = unit_cost(1, 3.0, 0.0, 1)
        self.assertEqual(result, {"step_seconds": 0.3333, "steps_per_day": 180})

    # 正常: 計算時間 0 でも、読み込みが 0 でなければ見積もれる
    def test_zero_compute_time(self):
        result = unit_cost(100, 100.0, 0.0, 10)
        self.assertEqual(result, {"step_seconds": 1.0, "steps_per_day": 600})

    # 空: 読み込みも計算時間も 0 なら 1 歩の時間が 0 になるので ValueError
    def test_zero_step_time_raises_value_error(self):
        with self.assertRaises(ValueError):
            unit_cost(0, 1.0, 0.0, 10)

    # 不正: 1 日の分数が 0 なら ValueError、1441 以上も ValueError
    def test_day_minutes_range(self):
        with self.assertRaises(ValueError):
            unit_cost(1, 1.0, 0.0, 0)
        with self.assertRaises(ValueError):
            unit_cost(1, 1.0, 0.0, 1441)

    # 不正: 帯域が 0 以下なら ValueError
    def test_bandwidth_must_be_positive(self):
        with self.assertRaises(ValueError):
            unit_cost(1, 0.0, 0.0, 10)

    # 不正: 負の計算時間は ValueError
    def test_negative_compute_raises_value_error(self):
        with self.assertRaises(ValueError):
            unit_cost(1, 1.0, -0.5, 10)

    # 不正: 無限大の帯域は ValueError
    def test_infinite_bandwidth_raises_value_error(self):
        with self.assertRaises(ValueError):
            unit_cost(1, float("inf"), 0.0, 10)

    # 不正: bytes_per_step が float なら TypeError
    def test_float_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            unit_cost(1.0, 1.0, 0.0, 10)

    # 不正: 引数に bool を渡したら TypeError
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            unit_cost(True, 1.0, 0.0, 10)
        with self.assertRaises(TypeError):
            unit_cost(1, 1.0, 0.0, True)

    # 不正: 帯域が文字列なら TypeError
    def test_string_bandwidth_raises_type_error(self):
        with self.assertRaises(TypeError):
            unit_cost(1, "1000", 0.0, 10)


if __name__ == "__main__":
    unittest.main()
