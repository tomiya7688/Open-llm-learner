"""wire_csv_column_consistency の配信 op 関数 run を検査する単体試験です。"""

import copy
import unittest
from unittest import mock

import wire_csv_column_consistency as wire
import csv_column_consistency as core


class TestWireCsvColumnConsistency(unittest.TestCase):
    # OP_NAME が仕様どおりの名前であることを確かめる
    def test_op_name(self):
        self.assertEqual(wire.OP_NAME, "utility_csv_column_consistency_op")

    # 通常の呼び出しで result キーを持つ dict が返ることを確かめる
    def test_normal_call_returns_result(self):
        out = wire.run({"text": "a,b\n1,2\n"})
        self.assertIsInstance(out, dict)
        self.assertIn("result", out)
        self.assertEqual(out["result"]["判定"], "一致")
        self.assertEqual(out["result"]["列数"], 2)

    # dict 以外の入力では TypeError になることを確かめる
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run("a,b\n")
        with self.assertRaises(TypeError):
            wire.run(None)

    # text が無いときは ValueError になることを確かめる
    def test_missing_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"delimiter": ","})

    # 指定した delimiter が core 関数へそのまま渡ることを確かめる
    def test_custom_delimiter_is_passed_through(self):
        with mock.patch.object(core, "csv_column_consistency", wraps=core.csv_column_consistency) as spy:
            out = wire.run({"text": "a;b\n1;2\n", "delimiter": ";"})
        spy.assert_called_once_with("a;b\n1;2\n", delimiter=";")
        self.assertEqual(out["result"]["判定"], "一致")
        self.assertEqual(out["result"]["列数"], 2)

    # delimiter を省いたとき core 関数には delimiter が渡されないことを確かめる
    def test_default_delimiter_not_passed_when_absent(self):
        with mock.patch.object(core, "csv_column_consistency", wraps=core.csv_column_consistency) as spy:
            wire.run({"text": "a,b\n"})
        spy.assert_called_once_with("a,b\n")

    # 入力 dict が変更されないことを確かめる
    def test_input_dict_not_mutated(self):
        params = {"text": "a,b\n1\n", "delimiter": ","}
        before = copy.deepcopy(params)
        out = wire.run(params)
        self.assertEqual(params, before)
        self.assertEqual(out["result"]["判定"], "不一致")


if __name__ == "__main__":
    unittest.main()
