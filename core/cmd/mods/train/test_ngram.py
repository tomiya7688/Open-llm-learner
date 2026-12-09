# N-gram Recipe の試験。数え方・確率の和・評価・生成の再現性を確かめる。
# {"責務":{"module":"ngram.py の学習・評価・生成を小さな例で確かめる"}}
import unittest

import ngram


class NgramTest(unittest.TestCase):
    # {"責務":{"test_counts":"二つの値の数え方が正しいことを確かめる"}}
    def test_counts(self):
        table = ngram.train_counts(b"abab", 2)
        self.assertEqual(table[(ord("a"),)], {ord("b"): 2})
        self.assertEqual(table[(ord("b"),)], {ord("a"): 1})

    # {"責務":{"test_probs_sum_to_one":"一つの文脈で全ての値の確率の和が 1 になることを確かめる"}}
    def test_probs_sum_to_one(self):
        table = ngram.train_counts(b"hello world", 3)
        ctx = (ord("l"), ord("o"))
        total = sum(ngram.next_prob(table, ctx, v, 0.5) for v in range(ngram.VOCAB))
        self.assertAlmostEqual(total, 1.0, places=9)

    # {"責務":{"test_unseen_context_is_uniform":"学習に無い文脈では一様分布になることを確かめる"}}
    def test_unseen_context_is_uniform(self):
        table = ngram.train_counts(b"aaaa", 2)
        self.assertAlmostEqual(ngram.next_prob(table, (ord("z"),), ord("q"), 1.0), 1 / ngram.VOCAB)

    # {"責務":{"test_lower_nll_on_training_like_data":"学習と同じ傾向のデータの負の対数尤度が、ランダムなデータより小さいことを確かめる"}}
    def test_lower_nll_on_training_like_data(self):
        train = b"the cat sat on the mat. " * 40
        table = ngram.train_counts(train, 3)
        same = ngram.evaluate_nll(table, b"the cat sat on the mat. ", 3, 0.1)
        other = ngram.evaluate_nll(table, bytes(range(200, 256)) * 2, 3, 0.1)
        self.assertLess(same, other)

    # {"責務":{"test_generate_is_reproducible":"同じ seed なら同じ生成結果になり、長さが n であることを確かめる"}}
    def test_generate_is_reproducible(self):
        table = ngram.train_counts(b"abcabcabc", 3)
        a = ngram.generate(table, b"ab", 3, 0.1, 12, seed=7)
        b = ngram.generate(table, b"ab", 3, 0.1, 12, seed=7)
        self.assertEqual(a, b)
        self.assertEqual(len(a), 12)

    # {"責務":{"test_invalid_order_and_short_data":"order が 2 未満・データが短すぎる時に ValueError になることを確かめる"}}
    def test_invalid_order_and_short_data(self):
        with self.assertRaises(ValueError):
            ngram.train_counts(b"abc", 1)
        with self.assertRaises(ValueError):
            ngram.train_counts(b"a", 3)
        with self.assertRaises(ValueError):
            ngram.evaluate_nll({}, b"a", 3, 0.1)


if __name__ == "__main__":
    unittest.main()
