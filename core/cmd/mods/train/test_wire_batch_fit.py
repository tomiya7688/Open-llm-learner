"""wire_batch_fit の配信 op の試験です。"""

import unittest

from wire_batch_fit import OP_NAME, run


class WireBatchFitTest(unittest.TestCase):
    # 試験の共通の前提を確かめる

    def test_op_name(self):
        # 配信 op の名前が仕様どおりか確かめる
        self.assertEqual(OP_NAME, "utility_batch_fit_op")

    def test_basic_result(self):
        # 余裕なしで割り切れる場合の結果を確かめる
        self.assertEqual(run({"free_bytes": 1000, "bytes_per_sample": 100}), {"batch_size": 10})

    def test_reserve_reduces_batch(self):
        # reserve_bytes を引いた残りで求めるか確かめる
        self.assertEqual(
            run({"free_bytes": 1000, "bytes_per_sample": 100, "reserve_bytes": 200}),
            {"batch_size": 8},
        )

    def test_reserve_omitted_equals_zero(self):
        # reserve_bytes の省略と 0 指定が同じ結果になるか確かめる
        self.assertEqual(
            run({"free_bytes": 950, "bytes_per_sample": 100}),
            run({"free_bytes": 950, "bytes_per_sample": 100, "reserve_bytes": 0}),
        )

    def test_insufficient_memory_returns_zero(self):
        # 空きが余裕以下なら 0 を返すか確かめる
        self.assertEqual(
            run({"free_bytes": 100, "bytes_per_sample": 10, "reserve_bytes": 100}),
            {"batch_size": 0},
        )

    def test_floor_division(self):
        # 小数になる分は切り捨てるか確かめる
        self.assertEqual(run({"free_bytes": 199, "bytes_per_sample": 100}), {"batch_size": 1})

    def test_params_not_dict_raises_type_error(self):
        # params が dict でなければ TypeError にするか確かめる
        with self.assertRaises(TypeError):
            run([("free_bytes", 1000)])

    def test_missing_required_key_raises_value_error(self):
        # 必須キーが無ければ ValueError にするか確かめる
        with self.assertRaises(ValueError):
            run({"bytes_per_sample": 100})
        with self.assertRaises(ValueError):
            run({"free_bytes": 1000})

    def test_bool_value_raises_type_error(self):
        # bool は整数として扱わず TypeError のまま伝えるか確かめる
        with self.assertRaises(TypeError):
            run({"free_bytes": True, "bytes_per_sample": 100})

    def test_negative_free_bytes_raises_value_error(self):
        # 負の空きは ValueError のまま伝えるか確かめる
        with self.assertRaises(ValueError):
            run({"free_bytes": -1, "bytes_per_sample": 100})

    def test_zero_bytes_per_sample_raises_value_error(self):
        # 一件あたりが 0 の場合は ValueError のまま伝えるか確かめる
        with self.assertRaises(ValueError):
            run({"free_bytes": 1000, "bytes_per_sample": 0})

    def test_negative_reserve_raises_value_error(self):
        # 負の余裕は ValueError のまま伝えるか確かめる
        with self.assertRaises(ValueError):
            run({"free_bytes": 1000, "bytes_per_sample": 100, "reserve_bytes": -5})

    def test_float_value_raises_type_error(self):
        # 小数の入力は TypeError のまま伝えるか確かめる
        with self.assertRaises(TypeError):
            run({"free_bytes": 1000.0, "bytes_per_sample": 100})


if __name__ == "__main__":
    unittest.main()
