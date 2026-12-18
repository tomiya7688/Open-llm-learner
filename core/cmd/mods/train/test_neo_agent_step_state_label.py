# neo_agent_step_state_label（U9243）の試験。標準ライブラリの unittest だけを使う。
# {"責務":"手順の状態の表示名の変換と拒否する入力を試験する"}
import unittest

from neo_agent_step_state_label import neo_agent_step_state_label


class NeoAgentStepStateLabelTest(unittest.TestCase):
    # {"責務":{"NeoAgentStepStateLabelTest":"手順の状態の表示名と拒否する入力を試験する"}}

    # {"責務":"四つの状態が対応する表示名になることを試験する"}
    def test_known_states_map_to_labels(self):
        # waiting・running・done・failed の表示名を確かめる
        self.assertEqual(neo_agent_step_state_label("waiting"), "待機中")
        self.assertEqual(neo_agent_step_state_label("running"), "実行中")
        self.assertEqual(neo_agent_step_state_label("done"), "完了")
        self.assertEqual(neo_agent_step_state_label("failed"), "失敗")

    # {"責務":"定義にない状態が ValueError になることを試験する"}
    def test_unknown_state_raises_value_error(self):
        # 未知の文字列、大文字、空文字は ValueError
        for value in ("unknown", "Done", ""):
            with self.assertRaises(ValueError):
                neo_agent_step_state_label(value)

    # {"責務":"str 以外（bool を含む）が TypeError になることを試験する"}
    def test_non_str_raises_type_error(self):
        # None、数値、bool は TypeError
        for value in (None, 1, True):
            with self.assertRaises(TypeError):
                neo_agent_step_state_label(value)


if __name__ == "__main__":
    unittest.main()
