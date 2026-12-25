# assist_ops_issue_d の試験。三値量子化・HDC/VSA・シフト重みの 3 操作について、正常系・型の誤り・欠落・未知の mode を確かめる
import unittest

import assist_ops_issue_d
import hdc_vsa
import shift_weights


class TestIssueDRegistry(unittest.TestCase):
    # {"責務":"登録の名前が固定の 3 件であることを確かめる","処理":["OPS の鍵を並べて比べる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_names_are_fixed(self):
        self.assertEqual(
            sorted(assist_ops_issue_d.OPS.keys()),
            sorted(["utility_ternary", "utility_hdc", "utility_shift"]),
        )


class TestTernaryOp(unittest.TestCase):
    # {"責務":"三値量子化の操作の正常系と誤りを確かめる","処理":["量子化の結果の形と誤差を確かめる","dict 以外・欠落の誤りを確かめる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_happy_path_returns_quantized_and_error(self):
        result = assist_ops_issue_d.run_ternary({"weights": [1.0, -1.0, 0.0, 0.1]})
        self.assertIn("quantized", result)
        self.assertIn("error", result)
        self.assertEqual(set(result["quantized"].keys()), {"values", "scale"})
        self.assertEqual(len(result["quantized"]["values"]), 4)
        self.assertGreaterEqual(result["error"], 0.0)

    def test_all_zero_weights_give_zero_error(self):
        result = assist_ops_issue_d.run_ternary({"weights": [0.0, 0.0]})
        self.assertEqual(result["quantized"]["values"], [0, 0])
        self.assertEqual(result["error"], 0.0)

    def test_non_dict_params_raise_type_error(self):
        with self.assertRaises(TypeError):
            assist_ops_issue_d.run_ternary([1.0, 2.0])

    def test_missing_weights_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_d.run_ternary({})


class TestHdcOp(unittest.TestCase):
    # {"責務":"HDC/VSA の操作の記録・検索・誤りを確かめる","処理":["record と cleanup の結果の形を確かめる","欠落・未知の mode・dict 以外の誤りを確かめる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_record_returns_vector_of_dim_length(self):
        result = assist_ops_issue_d.run_hdc({
            "mode": "record",
            "pairs": [["color", "red"], ["shape", "round"]],
            "dim": 64,
            "seed": 1,
        })
        self.assertEqual(len(result["vector"]), 64)

    def test_record_is_deterministic(self):
        params = {"mode": "record", "pairs": [["a", "x"]], "dim": 32, "seed": 7}
        self.assertEqual(
            assist_ops_issue_d.run_hdc(params)["vector"],
            assist_ops_issue_d.run_hdc(params)["vector"],
        )

    def test_cleanup_finds_exact_match(self):
        memory = {"a": hdc_vsa.random_hv(64, 1), "b": hdc_vsa.random_hv(64, 2)}
        result = assist_ops_issue_d.run_hdc({
            "mode": "cleanup",
            "query": memory["b"],
            "memory": memory,
        })
        self.assertEqual(result["name"], "b")
        self.assertAlmostEqual(result["score"], 1.0)

    def test_non_dict_params_raise_type_error(self):
        with self.assertRaises(TypeError):
            assist_ops_issue_d.run_hdc("record")

    def test_record_missing_pairs_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_d.run_hdc({"mode": "record", "dim": 8, "seed": 1})

    def test_cleanup_missing_memory_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_d.run_hdc({"mode": "cleanup", "query": [1, -1]})

    def test_unknown_mode_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_d.run_hdc({"mode": "bogus"})

    def test_missing_mode_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_d.run_hdc({})


class TestShiftOp(unittest.TestCase):
    # {"責務":"シフト重みの操作の積・演算数・誤りを確かめる","処理":["積の結果が 1 行の結果になることを確かめる","演算数の結果を確かめる","dict 以外・欠落の誤りを確かめる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_matvec_returns_one_row_result(self):
        weights = [1.0, 2.0, 4.0]
        x = [1.0, 1.0, 1.0]
        result = assist_ops_issue_d.run_shift({"weights": weights, "x": x})
        self.assertIn("y", result)
        self.assertEqual(len(result["y"]), 1)

    def test_matvec_matches_direct_computation(self):
        weights = [1.0, 2.0]
        x = [3.0, 5.0]
        row = [shift_weights.to_shift(w) for w in weights]
        expected = shift_weights.shift_matvec([row], x)
        result = assist_ops_issue_d.run_shift({"weights": weights, "x": x})
        self.assertEqual(result["y"], expected)

    def test_count_ops_returns_shift_add_count(self):
        result = assist_ops_issue_d.run_shift({"count_rows": 3, "count_cols": 4})
        self.assertEqual(result, {"ops": {"multiply": 0, "shift_add": 12}})

    def test_non_dict_params_raise_type_error(self):
        with self.assertRaises(TypeError):
            assist_ops_issue_d.run_shift([1.0])

    def test_missing_x_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_d.run_shift({"weights": [1.0]})

    def test_count_rows_without_cols_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_d.run_shift({"count_rows": 2})


if __name__ == "__main__":
    unittest.main()
