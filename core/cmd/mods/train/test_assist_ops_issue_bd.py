# assist_ops_issue_bd の試験（Issue #89）。標準ライブラリの unittest のみを使う。
import unittest

import assist_ops_issue_bd


class RunRecyclePlanTest(unittest.TestCase):
    # 試験の前に、標準の要求の辞書を用意する。
    def setUp(self):
        self.req = {
            "units": [
                {"name": "a", "params": 500, "usage": 0.9},
                {"name": "b", "params": 300, "usage": 0.1},
                {"name": "c", "params": 200, "usage": 0.5},
            ],
            "budget_params": 600,
            "rounds": 1,
        }

    # OPS に utility_recycle_plan が登録され、run_recycle_plan を指すことを確かめる。
    def test_ops_registers_recycle_plan(self):
        self.assertIs(assist_ops_issue_bd.OPS["utility_recycle_plan"], assist_ops_issue_bd.run_recycle_plan)

    # 正しい要求から plan の項目が返り、計画の内容が正しいことを確かめる。
    def test_returns_plan(self):
        result = assist_ops_issue_bd.run_recycle_plan(self.req)
        self.assertEqual(result["plan"]["rounds"][0]["recycle"], ["b", "c"])
        self.assertTrue(result["plan"]["within_budget"])

    # 要求が辞書でない時は TypeError になることを確かめる。
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            assist_ops_issue_bd.run_recycle_plan([self.req])

    # 必要な項目が一つでも欠けると ValueError（日本語）になることを確かめる。
    def test_missing_key_raises_value_error(self):
        for key in ("units", "budget_params", "rounds"):
            with self.subTest(key=key):
                req = dict(self.req)
                del req[key]
                with self.assertRaisesRegex(ValueError, key):
                    assist_ops_issue_bd.run_recycle_plan(req)

    # 値の型が不正な時は recycle_schedule の ValueError がそのまま出ることを確かめる。
    def test_bad_value_raises_value_error(self):
        req = dict(self.req)
        req["rounds"] = 0
        with self.assertRaises(ValueError):
            assist_ops_issue_bd.run_recycle_plan(req)

    # 要求の辞書を書き換えないことを確かめる。
    def test_request_not_mutated(self):
        before = dict(self.req)
        assist_ops_issue_bd.run_recycle_plan(self.req)
        self.assertEqual(self.req, before)


if __name__ == "__main__":
    unittest.main()
