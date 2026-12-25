"""hdc_vsa.py の単体試験。標準ライブラリの unittest のみを使う。"""

import random
import unittest

from hdc_vsa import (
    bind,
    bundle,
    cleanup,
    encode_sequence,
    make_record,
    permute,
    random_hv,
    similarity,
)


class RandomHvTest(unittest.TestCase):
    """random_hv の決定性と入力検証を試験する。"""

    def test_same_seed_gives_same_vector(self):
        # 同じ次元とシードなら、常に同じベクトルになる
        self.assertEqual(random_hv(64, 3), random_hv(64, 3))

    def test_different_seed_gives_different_vector(self):
        # シードが違えば、ほぼ確実に別のベクトルになる
        self.assertNotEqual(random_hv(64, 3), random_hv(64, 4))

    def test_values_are_bipolar_and_length_is_dim(self):
        # 長さは dim で、要素は +1 か -1 だけである
        v = random_hv(50, 11)
        self.assertEqual(len(v), 50)
        self.assertTrue(set(v) <= {1, -1})

    def test_dim_zero_raises(self):
        # 次元は 1 以上でなければならない
        with self.assertRaises(ValueError):
            random_hv(0, 1)

    def test_dim_bool_raises(self):
        # bool は整数として扱わず、拒否する
        with self.assertRaises(ValueError):
            random_hv(True, 1)

    def test_dim_float_raises(self):
        # 次元は整数でなければならない
        with self.assertRaises(ValueError):
            random_hv(4.0, 1)

    def test_seed_bool_raises(self):
        # シードも bool は拒否する
        with self.assertRaises(ValueError):
            random_hv(8, False)


class BindTest(unittest.TestCase):
    """bind の演算と入力検証を試験する。"""

    def test_bind_is_elementwise_product(self):
        # 要素ごとの積になる
        self.assertEqual(bind([1, -1, 1], [-1, -1, 1]), [-1, 1, 1])

    def test_bind_is_self_inverse(self):
        # 同じベクトルで2回束縛すると元に戻る
        a = random_hv(100, 1)
        b = random_hv(100, 2)
        self.assertEqual(bind(bind(a, b), b), a)

    def test_bind_length_mismatch_raises(self):
        # 長さが違うベクトルは束縛できない
        with self.assertRaises(ValueError):
            bind([1, -1], [1, -1, 1])


class BundleTest(unittest.TestCase):
    """bundle の多数決・同点規則と入力検証を試験する。"""

    def test_bundle_majority(self):
        # 位置ごとに多数派の符号が選ばれる
        vs = [[1, 1, -1], [1, -1, -1], [1, 1, -1]]
        self.assertEqual(bundle(vs), [1, 1, -1])

    def test_bundle_tie_becomes_plus_one(self):
        # 和が 0 になる同点は +1 になる
        self.assertEqual(bundle([[1, -1], [-1, 1]]), [1, 1])

    def test_bundle_empty_raises(self):
        # 空のリストは束ねられない
        with self.assertRaises(ValueError):
            bundle([])

    def test_bundle_unequal_length_raises(self):
        # 長さが一致しないベクトルは束ねられない
        with self.assertRaises(ValueError):
            bundle([[1, -1], [1, -1, 1]])

    def test_bundle_rejects_non_bipolar_value(self):
        # 0 など +1/-1 以外の要素は拒否する
        with self.assertRaises(ValueError):
            bundle([[1, 0]])


class SimilarityTest(unittest.TestCase):
    """similarity の範囲と入力検証を試験する。"""

    def test_self_similarity_is_one_and_opposite_is_minus_one(self):
        # 同じベクトルは 1.0、符号反転は -1.0 になる
        a = random_hv(40, 5)
        self.assertEqual(similarity(a, a), 1.0)
        self.assertEqual(similarity(a, [-x for x in a]), -1.0)

    def test_similarity_stays_in_bounds(self):
        # 異なるランダムベクトル同士でも値は [-1, 1] に収まる
        for seed in range(10):
            s = similarity(random_hv(30, seed), random_hv(30, seed + 100))
            self.assertTrue(-1.0 <= s <= 1.0)

    def test_similarity_length_mismatch_raises(self):
        # 長さが違う場合は類似度を求めない
        with self.assertRaises(ValueError):
            similarity([1, -1], [1])


class PermuteTest(unittest.TestCase):
    """permute の巡回シフトと入力検証を試験する。"""

    def test_permute_shifts_right(self):
        # 右へ1つずらすと末尾の要素が先頭に来る
        self.assertEqual(permute([1, 2, 3], 1), [3, 1, 2])

    def test_round_trip_restores_vector(self):
        # 同じ量を逆向きにずらすと元に戻る（負の k も含む）
        v = random_hv(17, 9)
        for k in (1, 5, 17, 20, -3):
            self.assertEqual(permute(permute(v, k), -k), v)

    def test_permute_rejects_non_int_k(self):
        # k は整数でなければならない
        with self.assertRaises(ValueError):
            permute([1, -1], 1.5)


class EncodeSequenceTest(unittest.TestCase):
    """encode_sequence の順序感度と入力検証を試験する。"""

    def test_order_matters(self):
        # 同じ要素でも並び順が違えば、符号化結果は区別される
        a, b = random_hv(1000, 21), random_hv(1000, 22)
        self.assertNotEqual(encode_sequence([a, b]), encode_sequence([b, a]))
        # 逆順との類似度は、同順との類似度より十分に低い
        same = similarity(encode_sequence([a, b]), encode_sequence([a, b]))
        swapped = similarity(encode_sequence([a, b]), encode_sequence([b, a]))
        self.assertGreater(same, swapped)

    def test_empty_sequence_raises(self):
        # 空の系列は符号化できない
        with self.assertRaises(ValueError):
            encode_sequence([])


class CleanupTest(unittest.TestCase):
    """cleanup の最近傍検索と入力検証を試験する。"""

    def setUp(self):
        self.memory = {f"item{i}": random_hv(1000, 100 + i) for i in range(5)}

    def test_exact_query_returns_its_name(self):
        # 記憶と同じベクトルを問い合わせると、その名前と 1.0 が返る
        name, score = cleanup(self.memory["item2"], self.memory)
        self.assertEqual(name, "item2")
        self.assertEqual(score, 1.0)

    def test_noisy_query_still_returns_right_item(self):
        # 約 10% の要素を反転させても、正しい名前が返る
        rng = random.Random(0)
        v = list(self.memory["item3"])
        for i in rng.sample(range(len(v)), 100):
            v[i] = -v[i]
        name, _ = cleanup(v, self.memory)
        self.assertEqual(name, "item3")

    def test_empty_memory_raises(self):
        # 記憶が空の時は検索できない
        with self.assertRaises(ValueError):
            cleanup([1, -1], {})

    def test_memory_not_dict_raises(self):
        # memory は dict でなければならない
        with self.assertRaises(ValueError):
            cleanup([1, -1], [[1, -1]])


class MakeRecordTest(unittest.TestCase):
    """make_record の記録の復元と入力検証を試験する。"""

    DIM = 2000
    SEED = 7

    def _memory_for_names(self, names):
        # make_record の番号付け（初出順、seed + 番号）と同じ規則で候補を作る
        return {name: random_hv(self.DIM, self.SEED + i) for i, name in enumerate(names)}

    def test_recovers_filler_for_role(self):
        # 役割 color で束縛を解くと、充填子 red が cleanup で取り出せる
        names = ["color", "red", "shape", "circle"]
        record = make_record([("color", "red"), ("shape", "circle")], self.DIM, self.SEED)
        memory = self._memory_for_names(names)
        probe = bind(record, memory["color"])
        candidates = {n: memory[n] for n in ("red", "circle", "shape")}
        name, score = cleanup(probe, candidates)
        self.assertEqual(name, "red")
        self.assertGreater(score, 0.3)

    def test_recovers_second_filler_for_other_role(self):
        # 2組目の役割 shape でも、充填子 circle が取り出せる
        names = ["color", "red", "shape", "circle"]
        record = make_record([("color", "red"), ("shape", "circle")], self.DIM, self.SEED)
        memory = self._memory_for_names(names)
        probe = bind(record, memory["shape"])
        candidates = {n: memory[n] for n in ("red", "circle", "color")}
        name, _ = cleanup(probe, candidates)
        self.assertEqual(name, "circle")

    def test_empty_pairs_raises(self):
        # 対が空の記録は作れない
        with self.assertRaises(ValueError):
            make_record([], 16, 1)

    def test_pair_shape_invalid_raises(self):
        # 対は2要素でなければならない
        with self.assertRaises(ValueError):
            make_record([("color",)], 16, 1)

    def test_name_not_str_raises(self):
        # 名前は文字列でなければならない
        with self.assertRaises(ValueError):
            make_record([("color", 3)], 16, 1)


if __name__ == "__main__":
    unittest.main()
