"""wire_storage_plan の配信 op の試験です。"""

import unittest

from wire_storage_plan import OP_NAME, run


class WireStoragePlanTest(unittest.TestCase):
    # 試験の共通の前提を確かめる

    def test_op_name(self):
        # 配信 op の名前が仕様どおりか確かめる
        self.assertEqual(OP_NAME, "utility_storage_plan_op")

    def test_store_when_load_is_faster(self):
        # 読込が再計算より速ければ store になるか確かめる
        # 1GB の読込は 1 秒、再計算は 10 秒
        self.assertEqual(
            run({"size_bytes": 10**9, "recompute_s": 10.0, "load_s_per_gb": 1.0}),
            {"strategy": "store"},
        )

    def test_recompute_when_load_is_slower(self):
        # 読込が再計算より遅ければ recompute になるか確かめる
        # 1GB の読込は 20 秒、再計算は 10 秒
        self.assertEqual(
            run({"size_bytes": 10**9, "recompute_s": 10.0, "load_s_per_gb": 20.0}),
            {"strategy": "recompute"},
        )

    def test_equal_time_chooses_store(self):
        # 読込と再計算が同じ時間なら store を選ぶか確かめる
        self.assertEqual(
            run({"size_bytes": 10**9, "recompute_s": 5.0, "load_s_per_gb": 5.0}),
            {"strategy": "store"},
        )

    def test_extra_keys_are_ignored(self):
        # 必須キー以外の余分なキーが結果に影響しないか確かめる
        self.assertEqual(
            run({"size_bytes": 0, "recompute_s": 0.0, "load_s_per_gb": 0.0, "note": "x"}),
            {"strategy": "store"},
        )

    def test_params_not_dict_raises_type_error(self):
        # params が dict でなければ TypeError にするか確かめる
        with self.assertRaises(TypeError):
            run([("size_bytes", 1)])
        with self.assertRaises(TypeError):
            run(None)

    def test_missing_required_key_raises_value_error(self):
        # 必須キーが一つでも無ければ ValueError にするか確かめる
        with self.assertRaises(ValueError):
            run({"recompute_s": 1.0, "load_s_per_gb": 1.0})
        with self.assertRaises(ValueError):
            run({"size_bytes": 1, "load_s_per_gb": 1.0})
        with self.assertRaises(ValueError):
            run({"size_bytes": 1, "recompute_s": 1.0})

    def test_bool_size_raises_type_error(self):
        # size_bytes の bool は TypeError のまま伝えるか確かめる
        with self.assertRaises(TypeError):
            run({"size_bytes": True, "recompute_s": 1.0, "load_s_per_gb": 1.0})

    def test_float_size_raises_type_error(self):
        # size_bytes の小数は TypeError のまま伝えるか確かめる
        with self.assertRaises(TypeError):
            run({"size_bytes": 1.0, "recompute_s": 1.0, "load_s_per_gb": 1.0})

    def test_negative_recompute_raises_value_error(self):
        # 負の再計算時間は ValueError のまま伝えるか確かめる
        with self.assertRaises(ValueError):
            run({"size_bytes": 1, "recompute_s": -1.0, "load_s_per_gb": 1.0})


if __name__ == "__main__":
    unittest.main()
