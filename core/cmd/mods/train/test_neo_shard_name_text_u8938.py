import unittest

from neo_shard_name_text_u8938 import shard_name_text


class ShardNameTextTest(unittest.TestCase):
    # 正常系: 4 桁ゼロ埋めの名前を確認する

    def test_builds_zero_padded_name(self):
        self.assertEqual(shard_name_text(0, 4), "part-0000-of-0004")
        self.assertEqual(shard_name_text(3, 4), "part-0003-of-0004")

    def test_keeps_digits_beyond_four(self):
        self.assertEqual(shard_name_text(12345, 12346), "part-12345-of-12346")

    # 範囲境界: 番号が全体数以上なら拒否する

    def test_index_equal_to_total_raises_value_error(self):
        with self.assertRaises(ValueError):
            shard_name_text(4, 4)

    def test_negative_index_and_small_total_raise_value_error(self):
        with self.assertRaises(ValueError):
            shard_name_text(-1, 4)
        with self.assertRaises(ValueError):
            shard_name_text(0, 0)

    # 型エラー: float・bool を拒否する

    def test_rejects_wrong_types_and_bool(self):
        with self.assertRaises(TypeError):
            shard_name_text(0.0, 4)
        with self.assertRaises(TypeError):
            shard_name_text(0, 4.0)
        with self.assertRaises(TypeError):
            shard_name_text(False, 4)


if __name__ == "__main__":
    unittest.main()
