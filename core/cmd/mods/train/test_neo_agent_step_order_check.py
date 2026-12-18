# neo_agent_step_order_check（U9245）の試験。標準ライブラリの unittest だけを使う。
# {"責務":"手順の番号の並びの検査の正常系・問題・型エラーを試験する"}
import unittest

from neo_agent_step_order_check import neo_agent_step_order_check


class NeoAgentStepOrderCheckTest(unittest.TestCase):
    # {"責務":{"NeoAgentStepOrderCheckTest":"手順の番号の並びの検査結果と拒否する入力を試験する"}}

    # {"責務":"1 から始まる連番と空の並びが ok になることを試験する"}
    def test_sequence_and_empty_are_ok(self):
        # [1, 2, 3] と空の並びは問題なし
        self.assertEqual(neo_agent_step_order_check([1, 2, 3]), {"ok": True, "problems": []})
        self.assertEqual(neo_agent_step_order_check([]), {"ok": True, "problems": []})

    # {"責務":"連番から外れた並びが問題になることを試験する"}
    def test_broken_sequence_is_problem(self):
        # [2, 1] は両方の位置が外れて二件、[1, 1, 3] は二番目だけが外れて一件
        result = neo_agent_step_order_check([2, 1])
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)
        result = neo_agent_step_order_check([1, 1, 3])
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # {"責務":"list 以外や int 以外の要素が TypeError になることを試験する"}
    def test_wrong_type_raises_type_error(self):
        # tuple、要素の bool、要素の文字列は TypeError
        with self.assertRaises(TypeError):
            neo_agent_step_order_check((1, 2))
        with self.assertRaises(TypeError):
            neo_agent_step_order_check([1, True])
        with self.assertRaises(TypeError):
            neo_agent_step_order_check([1, "2"])


if __name__ == "__main__":
    unittest.main()
