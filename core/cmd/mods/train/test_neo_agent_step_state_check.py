# neo_agent_step_state_check（U9244）の試験。標準ライブラリの unittest だけを使う。
# {"責務":"手順の状態の検査の正常系・問題・型エラーを試験する"}
import unittest

from neo_agent_step_state_check import neo_agent_step_state_check


class NeoAgentStepStateCheckTest(unittest.TestCase):
    # {"責務":{"NeoAgentStepStateCheckTest":"手順の状態の検査結果と拒否する入力を試験する"}}

    # {"責務":"四つの状態が ok になることを試験する"}
    def test_known_states_are_ok(self):
        # waiting・running・done・failed は問題なし
        for value in ("waiting", "running", "done", "failed"):
            self.assertEqual(neo_agent_step_state_check(value), {"ok": True, "problems": []})

    # {"責務":"定義にない状態が問題になることを試験する"}
    def test_unknown_state_is_problem(self):
        # 未知の文字列、大文字、空文字は問題として返す
        for value in ("unknown", "Done", ""):
            result = neo_agent_step_state_check(value)
            self.assertFalse(result["ok"])
            self.assertEqual(len(result["problems"]), 1)

    # {"責務":"str 以外（bool を含む）が TypeError になることを試験する"}
    def test_non_str_raises_type_error(self):
        # None、数値、bool は TypeError
        for value in (None, 1, True):
            with self.assertRaises(TypeError):
                neo_agent_step_state_check(value)


if __name__ == "__main__":
    unittest.main()
