# neo_agent_pause_label（U9267）の試験。標準ライブラリの unittest だけを使う。
# {"責務":"一時停止の理由コードから表示名への変換、範囲外と型違いの拒否、JSON風コメントの読めることを試験する"}
import json
import unittest
from pathlib import Path

from neo_agent_pause_label import neo_agent_pause_label


class NeoAgentPauseLabelTest(unittest.TestCase):
    # 正常系: 四つの理由コードがそれぞれの表示名になる

    def test_user_code_gives_user_label(self):
        self.assertEqual(neo_agent_pause_label("user"), "ユーザー操作による停止")

    def test_budget_code_gives_budget_label(self):
        self.assertEqual(neo_agent_pause_label("budget"), "予算の上限による停止")

    def test_error_code_gives_error_label(self):
        self.assertEqual(neo_agent_pause_label("error"), "エラーによる停止")

    def test_none_code_gives_none_label(self):
        self.assertEqual(neo_agent_pause_label("none"), "停止理由なし")

    # 異常系: 範囲外は ValueError、型違いは TypeError

    def test_unknown_code_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_agent_pause_label("timeout")

    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_pause_label(None)

    # JSON風コメントが、# を外すと json.loads で読めること

    def test_json_comment_is_valid(self):
        lines = Path(__file__).with_name("neo_agent_pause_label.py").read_text(encoding="utf-8").splitlines()
        index = next(i for i, line in enumerate(lines) if line.startswith("def neo_agent_pause_label"))
        self.assertIn("責務", json.loads(lines[index - 1][1:].strip()))


if __name__ == "__main__":
    unittest.main()
