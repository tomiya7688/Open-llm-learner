# neo_agent_pause_check（U9268）の試験。標準ライブラリの unittest だけを使う。
# {"責務":"一時停止の理由コードの既知判定、未知コードの問題化、型違いの拒否、JSON風コメントの読めることを試験する"}
import json
import unittest
from pathlib import Path

from neo_agent_pause_check import neo_agent_pause_check


class NeoAgentPauseCheckTest(unittest.TestCase):
    # 正常系: 既知の四つの理由コードは ok

    def test_known_codes_are_ok(self):
        for code in ("user", "budget", "error", "none"):
            with self.subTest(code=code):
                self.assertEqual(neo_agent_pause_check(code), {"ok": True, "problems": []})

    # 異常系: 未知のコードは problems に入る

    def test_unknown_code_is_problem(self):
        self.assertEqual(
            neo_agent_pause_check("timeout"),
            {"ok": False, "problems": ["未知の一時停止理由"]},
        )

    def test_empty_string_is_problem(self):
        self.assertFalse(neo_agent_pause_check("")["ok"])

    # 型違いは TypeError

    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_pause_check(1)

    # JSON風コメントが、# を外すと json.loads で読めること

    def test_json_comment_is_valid(self):
        lines = Path(__file__).with_name("neo_agent_pause_check.py").read_text(encoding="utf-8").splitlines()
        index = next(i for i, line in enumerate(lines) if line.startswith("def neo_agent_pause_check"))
        self.assertIn("責務", json.loads(lines[index - 1][1:].strip()))


if __name__ == "__main__":
    unittest.main()
