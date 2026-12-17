# test_neo_step_budget_text の試験。正常系と拒否系を確かめる。標準ライブラリ unittest のみ。ネットワークとファイル I/O は使わない。

import unittest

from neo_step_budget_text import step_budget_lines


# {"責務": {"StepBudgetLinesTest": "step_budget_lines の行の形、空の入力、型違い、負の値を確かめる"},
#  "処理": ["正常な計画が「枠N: M 歩」の行になることを確かめる", "空リストが空リストになることを確かめる", "要素の型違いが TypeError になることを確かめる", "負の要素と list でない入力が拒否されることを確かめる"]}
class StepBudgetLinesTest(unittest.TestCase):
    # 正常: 枠番号は 1 から振られ、「枠N: M 歩」の形になる
    def test_lines_format(self):
        self.assertEqual(
            step_budget_lines([120, 0, 50]),
            ["枠1: 120 歩", "枠2: 0 歩", "枠3: 50 歩"],
        )

    # 正常: 空リストは空リストを返す
    def test_empty_list(self):
        self.assertEqual(step_budget_lines([]), [])

    # 拒否: 要素が float や bool だと TypeError
    def test_wrong_element_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            step_budget_lines([1, 2.5])
        with self.assertRaises(TypeError):
            step_budget_lines([True])

    # 拒否: 負の要素は ValueError、list でない入力は TypeError
    def test_negative_and_non_list(self):
        with self.assertRaises(ValueError):
            step_budget_lines([10, -1])
        with self.assertRaises(TypeError):
            step_budget_lines((10, 20))


if __name__ == "__main__":
    unittest.main()
