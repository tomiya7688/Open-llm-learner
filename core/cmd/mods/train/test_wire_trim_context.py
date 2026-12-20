# wire_trim_context.run の単体試験。正常系・型エラー・キー欠落・非破壊性を確かめる。

import copy
import unittest

from chat_context_budget import trim_context
from wire_trim_context import OP_NAME, run


# {"責務":{"WireTrimContextTest":"run の正常系・異常系・非破壊性を試験する"},
#  "処理":["正常系で trim_context の結果と一致することを確かめる","dict 以外の入力で TypeError になることを確かめる","キー欠落で ValueError になることを確かめる","params が変わらないことを確かめる"],
#  "補足":"試験用の発言列は古い順で、トークン数を変えて予算の切れ目が分かるようにしている。"}
class WireTrimContextTest(unittest.TestCase):
    # 試験用の古い順の発言列
    def setUp(self):
        self.messages = [
            {"role": "user", "text": "a", "tokens": 3},
            {"role": "assistant", "text": "b", "tokens": 4},
            {"role": "user", "text": "c", "tokens": 5},
        ]

    # 正常系: 戻り値が trim_context の結果と一致することを確かめる
    def test_run_matches_trim_context(self):
        params = {"messages": self.messages, "budget_tokens": 9}
        expected = trim_context(self.messages, 9)
        self.assertEqual(run(params), {"messages": expected})
        self.assertEqual(OP_NAME, "utility_trim_context_op")

    # 異常系: dict でない入力は TypeError になることを確かめる
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            run(["messages", "budget_tokens"])
        with self.assertRaises(TypeError):
            run(None)

    # 異常系: 必要なキーが欠けていれば ValueError になることを確かめる
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"messages": self.messages})
        with self.assertRaises(ValueError):
            run({"budget_tokens": 9})
        with self.assertRaises(ValueError):
            run({})

    # 非破壊性: 実行後も params と発言列の内容が変わらないことを確かめる
    def test_params_are_not_mutated(self):
        params = {"messages": self.messages, "budget_tokens": 9}
        before = copy.deepcopy(params)
        run(params)
        self.assertEqual(params, before)
        self.assertEqual(set(params.keys()), {"messages", "budget_tokens"})


if __name__ == "__main__":
    unittest.main()
