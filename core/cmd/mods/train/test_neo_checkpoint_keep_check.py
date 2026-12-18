import unittest

from neo_checkpoint_keep_check import neo_checkpoint_keep_check


class NeoCheckpointKeepCheckTest(unittest.TestCase):
    # 正常系: 保存数が保持件数を超えた分だけ消す数になることを確認する

    def test_returns_excess_count(self):
        self.assertEqual(neo_checkpoint_keep_check(3, 5), 2)

    def test_returns_zero_when_not_over_keep(self):
        self.assertEqual(neo_checkpoint_keep_check(3, 3), 0)
        self.assertEqual(neo_checkpoint_keep_check(3, 0), 0)

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_checkpoint_keep_check(0, 1)
        with self.assertRaises(ValueError):
            neo_checkpoint_keep_check(1, -1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_checkpoint_keep_check(True, 1)
        with self.assertRaises(TypeError):
            neo_checkpoint_keep_check(1, 2.0)


if __name__ == "__main__":
    unittest.main()
