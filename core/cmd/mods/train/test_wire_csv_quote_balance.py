"""wire_csv_quote_balance の配信 op 挙動を確かめる単体試験です。"""

import copy
import unittest

import wire_csv_quote_balance as wire


class TestWireCsvQuoteBalance(unittest.TestCase):
    # OP_NAME の値が規定どおりか確かめる
    def test_op_name(self):
        self.assertEqual(wire.OP_NAME, "utility_csv_quote_balance_op")

    # 正常な入力で dict が返り、result キーを持つことを確かめる
    def test_normal_call_returns_result_key(self):
        out = wire.run({"text": 'a,"b,c"\nd,e'})
        self.assertIsInstance(out, dict)
        self.assertIn("result", out)
        self.assertEqual(out["result"], {"ok": True, "open_line": None})

    # 閉じていない引用符があれば open_line が返ることを確かめる
    def test_unclosed_quote_reports_line(self):
        out = wire.run({"text": 'a,b\n"c,d'})
        self.assertEqual(out["result"], {"ok": False, "open_line": 2})

    # dict 以外の入力で TypeError になることを確かめる
    def test_non_dict_raises_type_error(self):
        for bad in (None, "text", ["text"], 1):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    wire.run(bad)

    # text キーが無ければ ValueError になることを確かめる
    def test_missing_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 入力 dict が変更されないことを確かめる
    def test_input_not_mutated(self):
        params = {"text": 'x,"y\nz'}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
