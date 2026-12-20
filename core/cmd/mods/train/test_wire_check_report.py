"""wire_check_report の配信 op の試験です。"""

import unittest

import wire_check_report


class TestWireCheckReport(unittest.TestCase):
    # 正常系: 文字化けと長さの分布を渡すと、レポートの文字列を dict で返すことを確かめる
    def test_run_returns_report_dict(self):
        params = {
            "bad_text": [{"line": 3, "reason": "制御文字"}],
            "length_hist": {0: 2, 10: 5},
        }
        result = wire_check_report.run(params)
        self.assertIsInstance(result, dict)
        self.assertEqual(set(result.keys()), {"report"})
        self.assertIsInstance(result["report"], str)
        self.assertIn("## 文字化け", result["report"])
        self.assertIn("- 行 3: 制御文字", result["report"])
        self.assertIn("- 下限 10 文字以上: 5 件", result["report"])

    # 正常系: 文字化けが無いときは、その旨の文が入ることを確かめる
    def test_run_without_bad_text_reports_no_problem(self):
        result = wire_check_report.run({"bad_text": [], "length_hist": {}})
        self.assertIn("問題は見つかりませんでした。", result["report"])
        self.assertIn("データがありません。", result["report"])

    # 必須キーの欠落: 必須キーが無いと ValueError になることを確かめる
    def test_missing_bad_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_check_report.run({"length_hist": {}})

    # 必須キーの欠落: length_hist が無いと ValueError になることを確かめる
    def test_missing_length_hist_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_check_report.run({"bad_text": []})

    # dict でない入力: list を渡すと TypeError になることを確かめる
    def test_non_dict_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_check_report.run([("bad_text", []), ("length_hist", {})])

    # dict でない入力: None を渡すと TypeError になることを確かめる
    def test_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_check_report.run(None)

    # 値の型の誤り: bad_text が list でなければ build_check_report の TypeError が伝わることを確かめる
    def test_wrong_value_type_propagates_type_error(self):
        with self.assertRaises(TypeError):
            wire_check_report.run({"bad_text": "x", "length_hist": {}})

    # 公開情報: OP_NAME が仕様どおりであることを確かめる
    def test_op_name(self):
        self.assertEqual(wire_check_report.OP_NAME, "utility_check_report_op")


if __name__ == "__main__":
    unittest.main()
