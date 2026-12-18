# neo_agent_step_name_text（U9241）の試験。標準ライブラリの unittest だけを使う。
# {"責務":"手順名の表示文字列の正常系と拒否する入力を試験する"}
import unittest

from neo_agent_step_name_text import neo_agent_step_name_text


class NeoAgentStepNameTextTest(unittest.TestCase):
    # {"責務":{"NeoAgentStepNameTextTest":"手順名の表示文字列と拒否する入力を試験する"}}

    # {"責務":"通常の手順名が「手順: 名前」になることを試験する"}
    def test_formats_step_name(self):
        # 「準備」は「手順: 準備」になる
        self.assertEqual(neo_agent_step_name_text("準備"), "手順: 準備")

    # {"責務":"空の名前と空白だけの名前が ValueError になることを試験する"}
    def test_empty_or_blank_raises_value_error(self):
        # 空文字と空白だけの名前は ValueError
        with self.assertRaises(ValueError):
            neo_agent_step_name_text("")
        with self.assertRaises(ValueError):
            neo_agent_step_name_text("   ")

    # {"責務":"str 以外（bool を含む）が TypeError になることを試験する"}
    def test_non_str_raises_type_error(self):
        # None、数値、bool は TypeError
        for value in (None, 1, True):
            with self.assertRaises(TypeError):
                neo_agent_step_name_text(value)


if __name__ == "__main__":
    unittest.main()
