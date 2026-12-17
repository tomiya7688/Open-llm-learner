import unittest

from neo_shard_index_check import shard_index_check


class ShardIndexCheckTest(unittest.TestCase):
    # 正常系: 範囲内の番号が ok になることを確認する

    def test_first_index_is_ok(self):
        self.assertEqual(shard_index_check(0, 1), {"ok": True, "problems": []})

    def test_first_of_several_is_ok(self):
        self.assertEqual(shard_index_check(0, 4), {"ok": True, "problems": []})

    def test_middle_index_is_ok(self):
        self.assertEqual(shard_index_check(1, 2), {"ok": True, "problems": []})

    def test_last_index_is_ok(self):
        self.assertEqual(shard_index_check(3, 4), {"ok": True, "problems": []})

    def test_second_to_last_is_ok(self):
        self.assertEqual(shard_index_check(9, 10), {"ok": True, "problems": []})

    def test_large_total_last_index_is_ok(self):
        self.assertEqual(shard_index_check(99, 100), {"ok": True, "problems": []})

    def test_index_five_of_six_is_ok(self):
        self.assertEqual(shard_index_check(5, 6), {"ok": True, "problems": []})

    def test_result_has_only_ok_and_problems(self):
        self.assertEqual(set(shard_index_check(2, 3).keys()), {"ok", "problems"})

    # 拒否系: 範囲外の番号と不正な引数を確認する

    def test_index_equal_to_total_is_out_of_range(self):
        self.assertEqual(shard_index_check(4, 4), {"ok": False, "problems": ["範囲外"]})

    def test_index_above_total_is_out_of_range(self):
        self.assertEqual(shard_index_check(5, 4), {"ok": False, "problems": ["範囲外"]})

    def test_negative_index_is_out_of_range(self):
        self.assertEqual(shard_index_check(-1, 4), {"ok": False, "problems": ["範囲外"]})

    def test_large_index_is_out_of_range(self):
        self.assertEqual(shard_index_check(100, 10), {"ok": False, "problems": ["範囲外"]})

    def test_zero_total_is_value_error(self):
        with self.assertRaises(ValueError):
            shard_index_check(0, 0)

    def test_negative_total_is_value_error(self):
        with self.assertRaises(ValueError):
            shard_index_check(0, -2)

    def test_bool_index_is_type_error(self):
        with self.assertRaises(TypeError):
            shard_index_check(True, 4)

    def test_bool_total_is_type_error(self):
        with self.assertRaises(TypeError):
            shard_index_check(0, True)

    def test_float_index_is_type_error(self):
        with self.assertRaises(TypeError):
            shard_index_check(1.0, 4)

    def test_string_total_is_type_error(self):
        with self.assertRaises(TypeError):
            shard_index_check(0, "4")

    def test_none_index_is_type_error(self):
        with self.assertRaises(TypeError):
            shard_index_check(None, 4)


if __name__ == "__main__":
    unittest.main()
