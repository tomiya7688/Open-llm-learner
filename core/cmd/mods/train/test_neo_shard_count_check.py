import unittest

from neo_shard_count_check import shard_count_check


class ShardCountCheckTest(unittest.TestCase):
    # 正常系: 範囲内の代表値が ok になることを確認する

    def test_typical_value_is_ok(self):
        self.assertEqual(shard_count_check(5), {"ok": True, "problems": []})

    # 境界値: 下限と上限の両端を確認する

    def test_lower_bound_is_ok(self):
        self.assertEqual(shard_count_check(1), {"ok": True, "problems": []})

    def test_upper_bound_is_ok(self):
        self.assertEqual(shard_count_check(10000), {"ok": True, "problems": []})

    def test_zero_is_out_of_range(self):
        result = shard_count_check(0)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_above_upper_bound_is_out_of_range(self):
        result = shard_count_check(10001)
        self.assertFalse(result["ok"])
        self.assertIn("10000", result["problems"][0])

    def test_negative_is_out_of_range(self):
        result = shard_count_check(-3)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 型違い: bool と他の型で TypeError になることを確認する

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            shard_count_check(True)
        with self.assertRaises(TypeError):
            shard_count_check(False)

    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            shard_count_check(2.0)
        with self.assertRaises(TypeError):
            shard_count_check("3")
        with self.assertRaises(TypeError):
            shard_count_check(None)


if __name__ == "__main__":
    unittest.main()
