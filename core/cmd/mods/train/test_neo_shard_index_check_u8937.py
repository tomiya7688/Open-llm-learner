import unittest

from neo_shard_index_check_u8937 import shard_index_check


class ShardIndexCheckTest(unittest.TestCase):
    # 正常系: 範囲内の分割番号は ok になることを確認する

    def test_index_inside_range_is_ok(self):
        self.assertEqual(shard_index_check(0, 4), {"ok": True, "problems": []})
        self.assertEqual(shard_index_check(3, 4), {"ok": True, "problems": []})

    # 範囲境界: 分割数と同じ番号は範囲外になることを確認する

    def test_index_equal_to_count_is_out_of_range(self):
        self.assertEqual(
            shard_index_check(4, 4),
            {"ok": False, "problems": ["分割番号が範囲外"]},
        )

    def test_index_zero_with_count_one_is_ok(self):
        self.assertEqual(shard_index_check(0, 1), {"ok": True, "problems": []})

    def test_negative_index_and_small_count_raise_value_error(self):
        with self.assertRaises(ValueError):
            shard_index_check(-1, 4)
        with self.assertRaises(ValueError):
            shard_index_check(0, 0)

    # 型エラー: float・bool を拒否する

    def test_rejects_wrong_types_and_bool(self):
        with self.assertRaises(TypeError):
            shard_index_check(1.0, 4)
        with self.assertRaises(TypeError):
            shard_index_check(True, 4)
        with self.assertRaises(TypeError):
            shard_index_check(1, False)


if __name__ == "__main__":
    unittest.main()
