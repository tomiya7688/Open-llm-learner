# neo_agent_tool_name_check（U9192）の試験。標準ライブラリの unittest だけを使う。
# {"責務": "道具の名前の検査の正常系・境界・型エラーを試験する"}
import unittest

from neo_agent_tool_name_check import neo_agent_tool_name_check


class NeoAgentToolNameCheckTest(unittest.TestCase):
    # {"責務": {"NeoAgentToolNameCheckTest": "道具の名前の検査結果と拒否する入力を試験する"}}

    # 試験名: 規則を満たす名前は ok
    def test_valid_names_are_ok(self):
        # 英小文字で始まり、数字・アンダースコアを含む名前は ok
        self.assertTrue(neo_agent_tool_name_check("search")["ok"])
        self.assertTrue(neo_agent_tool_name_check("get_data2")["ok"])

    # 試験名: 字数の境界（1 字と 40 字は ok、41 字は不正）
    def test_length_boundaries(self):
        # 1 字は ok、40 字も ok、41 字は不正
        self.assertTrue(neo_agent_tool_name_check("a")["ok"])
        self.assertTrue(neo_agent_tool_name_check("a" * 40)["ok"])
        result = neo_agent_tool_name_check("a" * 41)
        self.assertEqual(result, {"ok": False, "problems": ["道具の名前が不正"]})

    # 試験名: 空文字は不正
    def test_empty_name_is_invalid(self):
        # 0 字は字数の下限を割るので不正
        self.assertEqual(neo_agent_tool_name_check("")["problems"], ["道具の名前が不正"])

    # 試験名: 先頭が英小文字でない・大文字・記号は不正
    def test_invalid_characters_are_rejected(self):
        # 先頭が数字や_、大文字、ハイフン、空白は不正
        for name in ["1abc", "_abc", "Abc", "a-b", "a b", "あいう"]:
            with self.subTest(name=name):
                self.assertFalse(neo_agent_tool_name_check(name)["ok"])

    # 試験名: 型が違う・bool は TypeError
    def test_wrong_type_raises_type_error(self):
        # None、int、bool は TypeError
        with self.assertRaises(TypeError):
            neo_agent_tool_name_check(None)
        with self.assertRaises(TypeError):
            neo_agent_tool_name_check(1)
        with self.assertRaises(TypeError):
            neo_agent_tool_name_check(True)


if __name__ == "__main__":
    unittest.main()
