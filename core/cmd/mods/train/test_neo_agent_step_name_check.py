# neo_agent_step_name_check（U9242）の試験。標準ライブラリの unittest だけを使う。
# {"責務":"手順名の検査の正常系・境界・型エラーを試験する"}
import unittest

from neo_agent_step_name_check import NAME_MAX_LENGTH, neo_agent_step_name_check


class NeoAgentStepNameCheckTest(unittest.TestCase):
    # {"責務":{"NeoAgentStepNameCheckTest":"手順名の検査結果と拒否する入力を試験する"}}

    # {"責務":"通常の名前と上限ちょうどの名前が ok になることを試験する"}
    def test_valid_names_are_ok(self):
        # 短い名前と 60 文字の名前は問題なし
        self.assertEqual(neo_agent_step_name_check("準備"), {"ok": True, "problems": []})
        self.assertTrue(neo_agent_step_name_check("あ" * NAME_MAX_LENGTH)["ok"])

    # {"責務":"上限を超える名前が問題になることを試験する"}
    def test_too_long_name_is_problem(self):
        # 61 文字は問題として返す
        result = neo_agent_step_name_check("あ" * (NAME_MAX_LENGTH + 1))
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # {"責務":"空の名前と空白だけの名前が問題になることを試験する"}
    def test_empty_or_blank_name_is_problem(self):
        # 空文字と空白だけの名前は問題として返す
        self.assertFalse(neo_agent_step_name_check("")["ok"])
        self.assertFalse(neo_agent_step_name_check("  ")["ok"])

    # {"責務":"str 以外（bool を含む）が TypeError になることを試験する"}
    def test_non_str_raises_type_error(self):
        # None、数値、bool は TypeError
        for value in (None, 1, True):
            with self.assertRaises(TypeError):
                neo_agent_step_name_check(value)


if __name__ == "__main__":
    unittest.main()
