# structure_token_budget の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"推定トークン数の切り上げ、上限との比較、不正な入力の拒否を試験する"}}
import unittest

from structure_token_budget import structure_token_budget


class StructureTokenBudgetTest(unittest.TestCase):
    # {"責務":{"StructureTokenBudgetTest":"structure_token_budget の正常・壊れた・空の入力を試験する"}}

    # 正常な例: 文字数 5 は切り上げて 3 トークン、上限 3 なら収まる
    def test_rounds_up_and_fits_at_limit(self):
        result = structure_token_budget("abcde", 3)
        self.assertEqual(result, {"fits": True, "estimated_tokens": 3})

    # 正常な例: 上限を 1 つ超えれば収まらない
    def test_over_limit_does_not_fit(self):
        result = structure_token_budget("abcdef", 2)
        self.assertEqual(result, {"fits": False, "estimated_tokens": 3})

    # 壊れた例: 上限が 0 なら ValueError
    def test_limit_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            structure_token_budget("abc", 0)

    # 壊れた例: 文字列でなければ TypeError、上限が整数でなければ TypeError
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            structure_token_budget(1, 3)
        with self.assertRaises(TypeError):
            structure_token_budget("abc", "3")

    # 空の入力: 空の文字列は ValueError
    def test_empty_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            structure_token_budget("", 1)


if __name__ == "__main__":
    unittest.main()
