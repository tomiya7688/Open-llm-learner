import unittest

from neo_shard_count_text import shard_count_text


class ShardCountTextTest(unittest.TestCase):
    # 正常系: 分割しない場合と分割する場合の表示を確認する

    def test_one_means_no_split(self):
        self.assertEqual(shard_count_text(1), "分割しない")

    def test_more_than_one_shows_count(self):
        self.assertEqual(shard_count_text(2), "2 個に分割")
        self.assertEqual(shard_count_text(16), "16 個に分割")

    # 範囲境界: 1 未満は拒否する

    def test_rejects_zero_and_negative(self):
        with self.assertRaises(ValueError):
            shard_count_text(0)
        with self.assertRaises(ValueError):
            shard_count_text(-1)

    # 型エラー: float・str・bool を拒否する

    def test_rejects_wrong_types_and_bool(self):
        with self.assertRaises(TypeError):
            shard_count_text(2.0)
        with self.assertRaises(TypeError):
            shard_count_text("2")
        with self.assertRaises(TypeError):
            shard_count_text(True)


if __name__ == "__main__":
    unittest.main()
