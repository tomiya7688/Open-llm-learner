# assist_ops_issue_s の試験。関係演算の op の入出力と、要求の誤りの扱い（TypeError・ValueError）を確かめる。
import unittest

import assist_ops_issue_s as ops


# {"責務":"関係演算の op の入出力と誤りの扱いを試験する","処理":["OPS の登録を確かめる","apply と discover の結果を確かめる","誤った要求で TypeError と ValueError が出ることを確かめる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"試験の失敗は unittest が報告する"}
class AssistOpsIssueSTest(unittest.TestCase):

    # {"責務":"OPS に二つの op が登録されていることを確かめる","処理":["OPS の鍵を比べる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"不一致は失敗"}
    def test_ops_registry_keys(self):
        self.assertEqual(
            set(ops.OPS.keys()),
            {"utility_relation_apply", "utility_relation_discover"},
        )

    # {"責務":"apply op が単位行列の出力を返すことを確かめる","処理":["単位行列の要求を渡す","output を比べる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"不一致は失敗"}
    def test_apply_identity_output(self):
        out = ops.OPS["utility_relation_apply"]({"vec": [2.0, 3.0], "matrix": [[1.0, 0.0], [0.0, 1.0]]})
        self.assertEqual(out, {"output": [2.0, 3.0]})

    # {"責務":"apply op が回転の出力を返すことを確かめる","処理":["回転の要求を渡す","output を近似で比べる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"不一致は失敗"}
    def test_apply_rotation_output(self):
        out = ops.run_relation_apply({"vec": [1.0, 0.0], "matrix": [[0.0, -1.0], [1.0, 0.0]]})
        self.assertAlmostEqual(out["output"][0], 0.0)
        self.assertAlmostEqual(out["output"][1], 1.0)

    # {"責務":"discover op が定数のずれを返すことを確かめる","処理":["組の要求を渡す","relations の offset を比べる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"不一致は失敗"}
    def test_discover_constant_shift(self):
        out = ops.run_relation_discover({"pairs": [[[1.0, 2.0], [4.0, 1.0]], [[0.0, 0.0], [3.0, -1.0]]]})
        self.assertEqual(len(out["relations"]), 1)
        self.assertAlmostEqual(out["relations"][0]["offset"][0], 3.0)
        self.assertAlmostEqual(out["relations"][0]["offset"][1], -1.0)
        self.assertAlmostEqual(out["relations"][0]["mean_error"], 0.0)

    # {"責務":"要求が辞書でない時に TypeError になることを確かめる","処理":["列を要求として渡す","TypeError を確かめる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"例外が出なければ失敗"}
    def test_non_dict_request_raises_type_error(self):
        with self.assertRaises(TypeError):
            ops.run_relation_apply([1.0, 2.0])
        with self.assertRaises(TypeError):
            ops.run_relation_discover("pairs")

    # {"責務":"apply で vec が無い時に ValueError になることを確かめる","処理":["matrix だけの要求を渡す","ValueError を確かめる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"例外が出なければ失敗"}
    def test_apply_missing_vec_raises(self):
        with self.assertRaises(ValueError):
            ops.run_relation_apply({"matrix": [[1.0]]})

    # {"責務":"apply で matrix が無い時に ValueError になることを確かめる","処理":["vec だけの要求を渡す","ValueError を確かめる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"例外が出なければ失敗"}
    def test_apply_missing_matrix_raises(self):
        with self.assertRaises(ValueError):
            ops.run_relation_apply({"vec": [1.0]})

    # {"責務":"discover で pairs が無い時に ValueError になることを確かめる","処理":["空の要求を渡す","ValueError を確かめる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"例外が出なければ失敗"}
    def test_discover_missing_pairs_raises(self):
        with self.assertRaises(ValueError):
            ops.run_relation_discover({})

    # {"責務":"組が二要素でない時に ValueError になることを確かめる","処理":["三要素の組を含む要求を渡す","ValueError を確かめる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"例外が出なければ失敗"}
    def test_discover_bad_pair_shape_raises(self):
        with self.assertRaises(ValueError):
            ops.run_relation_discover({"pairs": [[[1.0], [2.0], [3.0]]]})

    # {"責務":"OPS 経由の apply で形の誤りが ValueError になることを確かめる","処理":["行の長さが違う要求を OPS から呼ぶ","ValueError を確かめる"],"引数":{},"戻り値":"なし","副作用":"なし","エラー":"例外が出なければ失敗"}
    def test_ops_apply_shape_error_raises(self):
        with self.assertRaises(ValueError):
            ops.OPS["utility_relation_apply"]({"vec": [1.0, 2.0], "matrix": [[1.0]]})


if __name__ == "__main__":
    unittest.main()
