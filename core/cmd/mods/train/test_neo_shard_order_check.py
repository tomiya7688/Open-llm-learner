import unittest

from neo_shard_order_check import neo_shard_order_check


class NeoShardOrderCheckTest(unittest.TestCase):
    # 正常系: 連番の並びを確認する

    def test_single_zero_is_ok(self):
        self.assertEqual(neo_shard_order_check([0]), {"ok": True, "problems": []})

    def test_sequence_is_ok(self):
        self.assertEqual(neo_shard_order_check([0, 1, 2, 3]), {"ok": True, "problems": []})

    def test_two_items_ok(self):
        self.assertTrue(neo_shard_order_check([0, 1])["ok"])

    def test_ten_items_ok(self):
        self.assertTrue(neo_shard_order_check(list(range(10)))["ok"])

    def test_problems_empty_when_ok(self):
        self.assertEqual(neo_shard_order_check([0, 1, 2])["problems"], [])

    def test_tuple_like_list_ok_with_large_count(self):
        self.assertTrue(neo_shard_order_check(list(range(100)))["ok"])

    def test_gap_is_not_ok(self):
        self.assertEqual(
            neo_shard_order_check([0, 2]),
            {"ok": False, "problems": ["分割番号が連番でない"]},
        )

    def test_shifted_start_is_not_ok(self):
        self.assertFalse(neo_shard_order_check([1, 2, 3])["ok"])

    def test_reversed_is_not_ok(self):
        self.assertFalse(neo_shard_order_check([1, 0])["ok"])

    def test_duplicate_is_not_ok(self):
        self.assertFalse(neo_shard_order_check([0, 0, 1])["ok"])

    # 拒否系: 空・型違い（bool を含む）を確認する

    def test_empty_list_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_shard_order_check([])

    def test_non_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_shard_order_check((0, 1))

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_shard_order_check(None)

    def test_float_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_shard_order_check([0, 1.0])

    def test_str_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_shard_order_check([0, "1"])

    def test_bool_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_shard_order_check([False, True])


if __name__ == "__main__":
    unittest.main()
