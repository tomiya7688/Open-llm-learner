# layer_drop_plan.drop_mask の試験。先頭・末尾の保証、再現性、keep_prob=1 の全実行、不正な引数の ValueError を確かめる。
# 外部への通信・保存は行わない。

import unittest

from layer_drop_plan import drop_mask


# {"責務":{"LayerDropPlanTest":"drop_mask の性質と不正な引数の扱いを試験する"},
#  "補足":"試験は乱数の種を変えて多数回行い、確率的な動作でも先頭・末尾の保証が崩れないことを確かめる。"}
class LayerDropPlanTest(unittest.TestCase):

    # {"責務":{"test_first_and_last_always_true":"先頭と末尾が、種と keep_prob によらず必ず True であることを確かめる"},
    #  "処理":"種 0〜199、keep_prob を 0.01・0.5・1 で試す。"}
    def test_first_and_last_always_true(self):
        for keep_prob in (0.01, 0.5, 1.0):
            for seed in range(200):
                mask = drop_mask(8, keep_prob, seed)
                self.assertTrue(mask[0], (keep_prob, seed))
                self.assertTrue(mask[-1], (keep_prob, seed))

    # {"責務":{"test_same_seed_same_result":"同じ種なら同じ結果になることを確かめる"}}
    def test_same_seed_same_result(self):
        first = drop_mask(12, 0.6, 42)
        second = drop_mask(12, 0.6, 42)
        self.assertEqual(first, second)

    # {"責務":{"test_keep_prob_one_keeps_all":"keep_prob=1 の時、全部の層が True になることを確かめる"}}
    def test_keep_prob_one_keeps_all(self):
        for seed in range(50):
            self.assertEqual(drop_mask(10, 1, seed), [True] * 10)

    # {"責務":{"test_length_matches_n_layer":"返される列の長さが n_layer と同じであることを確かめる"}}
    def test_length_matches_n_layer(self):
        self.assertEqual(len(drop_mask(7, 0.5, 1)), 7)
        self.assertEqual(drop_mask(1, 0.5, 1), [True])
        self.assertEqual(drop_mask(2, 0.5, 1), [True, True])

    # {"責務":{"test_invalid_keep_prob_raises":"不正な keep_prob で ValueError になることを確かめる"}}
    def test_invalid_keep_prob_raises(self):
        for bad in (0, 0.0, -0.1, 1.01, 2, float("nan"), float("inf"), True, "0.5", None):
            with self.subTest(keep_prob=bad):
                with self.assertRaises(ValueError):
                    drop_mask(4, bad, 0)

    # {"責務":{"test_invalid_n_layer_raises":"不正な n_layer で ValueError になることを確かめる"}}
    def test_invalid_n_layer_raises(self):
        for bad in (0, -1, 2.0, True, "4", None):
            with self.subTest(n_layer=bad):
                with self.assertRaises(ValueError):
                    drop_mask(bad, 0.5, 0)


if __name__ == "__main__":
    unittest.main()
