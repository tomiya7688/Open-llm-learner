"""wire_loss_summary の配信 op run を検査する試験です。"""

import unittest

from wire_loss_summary import OP_NAME, run


class TestWireLossSummary(unittest.TestCase):
    # 正常系: 数値の列を渡すと summarize_loss と同じ dict が返ることを確かめる
    def test_run_returns_summary(self):
        result = run({"values": [3.0, 1.0, 2.5]})
        self.assertEqual(result, {"count": 3, "min": 1.0, "max": 3.0, "last": 2.5})

    # 正常系: 空の列は件数 0 と None だけを返すことを確かめる
    def test_run_empty_values(self):
        result = run({"values": []})
        self.assertEqual(result, {"count": 0, "min": None, "max": None, "last": None})

    # 正常系: 配信 op の名前が仕様どおりであることを確かめる
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_loss_summary_op")

    # 異常系: values が無ければ ValueError になることを確かめる
    def test_missing_values_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # 異常系: params が dict でなければ TypeError になることを確かめる
    def test_non_dict_params_raises_type_error(self):
        for bad in (None, [1.0, 2.0], "values", 3):
            with self.subTest(params=bad):
                with self.assertRaises(TypeError):
                    run(bad)

    # 異常系: 要素の型誤り・nan は summarize_loss の例外がそのまま伝わることを確かめる
    def test_invalid_element_propagates_error(self):
        with self.assertRaises(TypeError):
            run({"values": [1.0, True]})
        with self.assertRaises(ValueError):
            run({"values": [float("nan")]})


if __name__ == "__main__":
    unittest.main()
