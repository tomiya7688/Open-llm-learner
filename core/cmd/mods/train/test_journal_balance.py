"""journal_balance.check_balance の単体試験（unittest）。"""

import unittest

from journal_balance import check_balance


class CheckBalanceTest(unittest.TestCase):
    # 正しい例: 1200.50 を借方2行・貸方2行に分けても一致する。
    def test_balanced_example(self):
        lines = [
            {"side": "debit", "amount": "1200.50"},
            {"side": "debit", "amount": "0"},
            {"side": "credit", "amount": "600.25"},
            {"side": "credit", "amount": 600.25},
        ]
        result = check_balance(lines)
        self.assertEqual(result["debit_total"], "1200.50")
        self.assertEqual(result["credit_total"], "1200.50")
        self.assertTrue(result["balanced"])
        self.assertEqual(result["difference"], "0.00")

    # 不一致: 差額は借方から貸方を引いた符号付きの文字列になる。
    def test_unbalanced_signed_difference(self):
        lines = [
            {"side": "debit", "amount": "1000"},
            {"side": "credit", "amount": "1200.50"},
        ]
        result = check_balance(lines)
        self.assertFalse(result["balanced"])
        self.assertEqual(result["difference"], "-200.50")

        reverse = check_balance([
            {"side": "debit", "amount": "1200.50"},
            {"side": "credit", "amount": "1000"},
        ])
        self.assertEqual(reverse["difference"], "200.50")

    # 小数の精度: 0.1 + 0.2 は二進では誤差が出るが、Decimal なら 0.3 と一致する。
    def test_decimal_exactness(self):
        lines = [
            {"side": "debit", "amount": "0.1"},
            {"side": "debit", "amount": "0.2"},
            {"side": "credit", "amount": "0.3"},
        ]
        result = check_balance(lines)
        self.assertTrue(result["balanced"])
        self.assertEqual(result["debit_total"], "0.3")
        self.assertEqual(result["difference"], "0.0")

    # 空の list は ValueError。
    def test_empty_list_raises_value_error(self):
        with self.assertRaises(ValueError):
            check_balance([])

    # 側が debit と credit 以外なら ValueError。
    def test_bad_side_raises_value_error(self):
        with self.assertRaises(ValueError):
            check_balance([{"side": "income", "amount": "100"}])

    # 負の金額は ValueError。
    def test_negative_amount_raises_value_error(self):
        with self.assertRaises(ValueError):
            check_balance([
                {"side": "debit", "amount": "-1"},
                {"side": "credit", "amount": "1"},
            ])

    # 真偽値の金額は ValueError（int の仲間だが金額として受け付けない）。
    def test_bool_amount_raises_value_error(self):
        with self.assertRaises(ValueError):
            check_balance([{"side": "debit", "amount": True}])

    # list でない入力は TypeError。
    def test_non_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_balance({"side": "debit", "amount": "1"})

    # 追加: 行が dict でない時は TypeError。
    def test_non_dict_item_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_balance(["debit 100"])

    # 追加: NaN・解析できない文字列・無限大は ValueError。
    def test_nan_and_unparseable_raise_value_error(self):
        with self.assertRaises(ValueError):
            check_balance([{"side": "debit", "amount": "NaN"}])
        with self.assertRaises(ValueError):
            check_balance([{"side": "debit", "amount": "abc"}])
        with self.assertRaises(ValueError):
            check_balance([{"side": "debit", "amount": "Infinity"}])

    # 追加: 整数の金額と文字列の金額を混ぜても一致を判定できる。
    def test_int_and_string_amounts_mix(self):
        result = check_balance([
            {"side": "debit", "amount": 500},
            {"side": "credit", "amount": "500"},
        ])
        self.assertTrue(result["balanced"])
        self.assertEqual(result["difference"], "0")


if __name__ == "__main__":
    unittest.main()
