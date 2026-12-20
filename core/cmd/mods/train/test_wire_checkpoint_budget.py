"""wire_checkpoint_budget.run の試験です。正常系・必須キーの欠落・dict でない入力を確かめます。"""

import unittest

import wire_checkpoint_budget as wire


class WireCheckpointBudgetTest(unittest.TestCase):
    # 正常系: 世代数と 1 件の大きさから合計バイトと GB を返す
    def test_run_returns_total_bytes_and_gb(self):
        result = wire.run({"max_count": 3, "size_bytes": 2 * 10**9})
        self.assertEqual(result["total_bytes"], 6 * 10**9)
        self.assertAlmostEqual(result["total_gb"], 6.0)

    # 正常系: max_count が 0 の時は合計 0 を返す
    def test_run_with_zero_count_returns_zero(self):
        result = wire.run({"max_count": 0, "size_bytes": 500})
        self.assertEqual(result, {"total_bytes": 0, "total_gb": 0.0})

    # 必須キーの欠落: max_count が無ければ ValueError
    def test_missing_max_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"size_bytes": 100})

    # 必須キーの欠落: size_bytes が無ければ ValueError
    def test_missing_size_bytes_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"max_count": 2})

    # dict でない入力: list や文字列は TypeError
    def test_non_dict_input_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([3, 100])
        with self.assertRaises(TypeError):
            wire.run("max_count=3")

    # 値の誤り: 負の値は estimate_budget の ValueError をそのまま伝える
    def test_negative_value_propagates_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"max_count": -1, "size_bytes": 100})

    # 定数: OP_NAME が仕様どおりである
    def test_op_name(self):
        self.assertEqual(wire.OP_NAME, "utility_checkpoint_budget_op")


if __name__ == "__main__":
    unittest.main()
