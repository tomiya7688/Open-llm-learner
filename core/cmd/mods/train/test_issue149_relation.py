# issue149_relation の試験。適用・合成・平均差からの関係推定の正しさと、形や値の誤りの検出を確かめる。
import unittest

import issue149_relation as rel


# {"責務":"関係演算の試験を行う","処理":["適用・合成・推定の結果を確かめる","形の誤りや値の誤りで ValueError が出ることを確かめる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"試験の失敗は unittest が報告する"}
class Issue149RelationTest(unittest.TestCase):

    # {"責務":"単位行列の適用でベクトルが変わらないことを確かめる","処理":["単位行列と入力を渡す","出力が入力と同じかを比べる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"不一致は失敗"}
    def test_apply_identity_keeps_vector(self):
        identity = [[1.0, 0.0], [0.0, 1.0]]
        self.assertEqual(rel.relation_apply([3.0, -2.0], identity), [3.0, -2.0])

    # {"責務":"90度の回転行列で (1, 0) が (0, 1) に移ることを確かめる","処理":["回転行列を渡す","出力を近似で比べる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"不一致は失敗"}
    def test_apply_rotation_90_degrees(self):
        rotation = [[0.0, -1.0], [1.0, 0.0]]
        out = rel.relation_apply([1.0, 0.0], rotation)
        self.assertAlmostEqual(out[0], 0.0)
        self.assertAlmostEqual(out[1], 1.0)

    # {"責務":"回転を二回行うと 180 度回ることを確かめる","処理":["回転を合成する","入力に適用する"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"不一致は失敗"}
    def test_apply_twice_rotation_is_180(self):
        rotation = [[0.0, -1.0], [1.0, 0.0]]
        double = rel.compose(rotation, rotation)
        out = rel.relation_apply([1.0, 2.0], double)
        self.assertAlmostEqual(out[0], -1.0)
        self.assertAlmostEqual(out[1], -2.0)

    # {"責務":"行列とベクトルの適用が行数分の出力を返すことを確かめる","処理":["二行三列の行列を渡す","出力の長さを比べる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"不一致は失敗"}
    def test_apply_output_length_equals_rows(self):
        matrix = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]]
        self.assertEqual(len(rel.relation_apply([1.0, 2.0, 3.0], matrix)), 2)

    # {"責務":"空の行列の適用が空の列を返すことを確かめる","処理":["行を持たない行列を渡す","空の列になるかを比べる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"不一致は失敗"}
    def test_apply_empty_matrix_returns_empty(self):
        self.assertEqual(rel.relation_apply([1.0, 2.0], []), [])

    # {"責務":"行の長さが vec と違う時に ValueError になることを確かめる","処理":["短い行を含む行列を渡す","ValueError を確かめる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"例外が出なければ失敗"}
    def test_apply_row_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            rel.relation_apply([1.0, 2.0], [[1.0, 0.0, 0.0]])

    # {"責務":"数でない要素を含む vec で ValueError になることを確かめる","処理":["文字列を含む vec を渡す","ValueError を確かめる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"例外が出なければ失敗"}
    def test_apply_non_number_vector_raises(self):
        with self.assertRaises(ValueError):
            rel.relation_apply(["a", 1.0], [[1.0, 0.0]])

    # {"責務":"無限大を含む vec で ValueError になることを確かめる","処理":["無限大を含む vec を渡す","ValueError を確かめる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"例外が出なければ失敗"}
    def test_apply_infinite_value_raises(self):
        with self.assertRaises(ValueError):
            rel.relation_apply([float("inf"), 1.0], [[1.0, 0.0]])

    # {"責務":"合成が結合則を満たすことを小さな例で確かめる","処理":["三つの行列を用意する","(AB)C と A(BC) を比べる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"不一致は失敗"}
    def test_compose_associativity_small_example(self):
        a = [[1.0, 2.0], [3.0, 4.0]]
        b = [[0.0, 1.0], [1.0, 0.0]]
        c = [[2.0, 0.0], [0.0, 3.0]]
        left = rel.compose(rel.compose(a, b), c)
        right = rel.compose(a, rel.compose(b, c))
        self.assertEqual(left, right)

    # {"責務":"二つの行列の積の値を具体例で確かめる","処理":["二つの行列の積を求める","期待値と比べる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"不一致は失敗"}
    def test_compose_known_values(self):
        a = [[1.0, 2.0], [3.0, 4.0]]
        b = [[0.0, 1.0], [1.0, 0.0]]
        self.assertEqual(rel.compose(a, b), [[2.0, 1.0], [4.0, 3.0]])

    # {"責務":"右の行列の列数が積の列数になることを確かめる","処理":["二行三列と三行一列の積を求める","形を比べる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"不一致は失敗"}
    def test_compose_output_shape(self):
        m1 = [[1.0, 0.0, 2.0], [0.0, 1.0, 1.0]]
        m2 = [[1.0], [2.0], [3.0]]
        out = rel.compose(m1, m2)
        self.assertEqual(len(out), 2)
        self.assertEqual(len(out[0]), 1)

    # {"責務":"内側の次元が合わない積で ValueError になることを確かめる","処理":["行の長さが合わない二つの行列を渡す","ValueError を確かめる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"例外が出なければ失敗"}
    def test_compose_inner_dimension_mismatch_raises(self):
        with self.assertRaises(ValueError):
            rel.compose([[1.0, 2.0]], [[1.0, 2.0]])

    # {"責務":"m2 の行の長さが揃わない時に ValueError になることを確かめる","処理":["長さの違う行を持つ m2 を渡す","ValueError を確かめる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"例外が出なければ失敗"}
    def test_compose_ragged_second_matrix_raises(self):
        with self.assertRaises(ValueError):
            rel.compose([[1.0, 0.0]], [[1.0, 2.0], [3.0]])

    # {"責務":"定数のずれを一つの組から正しく推定することを確かめる","処理":["差が一定の組を渡す","offset が差と一致するかを比べる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"不一致は失敗"}
    def test_discover_offset_exact_for_constant_shift(self):
        pairs = [([1.0, 2.0], [4.0, 1.0]), ([0.0, 0.0], [3.0, -1.0]), ([5.0, -2.0], [8.0, -3.0])]
        result = rel.discover_relations(pairs)
        self.assertEqual(len(result), 1)
        self.assertAlmostEqual(result[0]["offset"][0], 3.0)
        self.assertAlmostEqual(result[0]["offset"][1], -1.0)

    # {"責務":"全ての組が同じ差の時に mean_error が 0 になることを確かめる","処理":["差が一定の組を渡す","mean_error を比べる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"不一致は失敗"}
    def test_discover_mean_error_zero_for_constant_shift(self):
        pairs = [([1.0, 2.0], [4.0, 1.0]), ([0.0, 0.0], [3.0, -1.0])]
        result = rel.discover_relations(pairs)
        self.assertAlmostEqual(result[0]["mean_error"], 0.0)

    # {"責務":"差がばらつく時に mean_error が正になることを確かめる","処理":["ずれのある組を渡す","mean_error の値を比べる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"不一致は失敗"}
    def test_discover_mean_error_positive_when_spread(self):
        pairs = [([0.0, 0.0], [0.0, 0.0]), ([0.0, 0.0], [2.0, 0.0])]
        result = rel.discover_relations(pairs)
        self.assertAlmostEqual(result[0]["offset"][0], 1.0)
        self.assertAlmostEqual(result[0]["mean_error"], 1.0)

    # {"責務":"空の組の列で ValueError になることを確かめる","処理":["空の列を渡す","ValueError を確かめる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"例外が出なければ失敗"}
    def test_discover_empty_pairs_raises(self):
        with self.assertRaises(ValueError):
            rel.discover_relations([])

    # {"責務":"a と b の次元が違う組で ValueError になることを確かめる","処理":["次元の違う組を渡す","ValueError を確かめる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"例外が出なければ失敗"}
    def test_discover_dimension_mismatch_raises(self):
        with self.assertRaises(ValueError):
            rel.discover_relations([([1.0, 2.0], [1.0])])

    # {"責務":"負の tol で ValueError になることを確かめる","処理":["負の tol を渡す","ValueError を確かめる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"例外が出なければ失敗"}
    def test_discover_negative_tol_raises(self):
        with self.assertRaises(ValueError):
            rel.discover_relations([([1.0], [2.0])], tol=-1.0)

    # {"責務":"結果が offset と mean_error の二つの鍵だけを持つことを確かめる","処理":["一つの組で推定する","鍵の集合を比べる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"不一致は失敗"}
    def test_discover_result_keys(self):
        result = rel.discover_relations([([1.0], [2.0])])
        self.assertEqual(set(result[0].keys()), {"offset", "mean_error"})


if __name__ == "__main__":
    unittest.main()
