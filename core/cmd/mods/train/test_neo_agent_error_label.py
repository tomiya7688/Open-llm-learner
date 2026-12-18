# neo_agent_error_label（U9251）の試験。標準ライブラリの unittest だけを使う。
import unittest

from neo_agent_error_label import neo_agent_error_label


class NeoAgentErrorLabelTest(unittest.TestCase):
    # 表示名の変換と、範囲外・型違いの拒否を試験する

    # 試験名: 4 種類の失敗の種類が表示名になる
    def test_known_kinds_map_to_labels(self):
        self.assertEqual(neo_agent_error_label("timeout"), "タイムアウト")
        self.assertEqual(neo_agent_error_label("tool_error"), "ツールエラー")
        self.assertEqual(neo_agent_error_label("policy"), "ポリシー違反")
        self.assertEqual(neo_agent_error_label("unknown"), "不明")

    # 試験名: 一覧にない文字列は ValueError
    def test_unknown_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_agent_error_label("crash")

    # 試験名: 文字列でない値は TypeError
    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_error_label(1)


if __name__ == "__main__":
    unittest.main()
