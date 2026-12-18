# neo_agent_resume_text（U9269）の試験。標準ライブラリの unittest だけを使う。
# {"責務":"再開段階の文言化、負の値と型違いの拒否、JSON風コメントの読めることを試験する"}
import json
import unittest
from pathlib import Path

from neo_agent_resume_text import neo_agent_resume_text


class NeoAgentResumeTextTest(unittest.TestCase):
    # 正常系: 段階番号が文言に入る

    def test_zero_gives_stage_zero_text(self):
        self.assertEqual(neo_agent_resume_text(0), "段階 0 から再開")

    def test_positive_stage_is_in_text(self):
        self.assertEqual(neo_agent_resume_text(7), "段階 7 から再開")

    # 異常系: 負は ValueError、型違いと bool は TypeError

    def test_negative_stage_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_agent_resume_text(-1)

    def test_bool_and_float_raise_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_resume_text(True)
        with self.assertRaises(TypeError):
            neo_agent_resume_text(1.0)

    # JSON風コメントが、# を外すと json.loads で読めること

    def test_json_comment_is_valid(self):
        lines = Path(__file__).with_name("neo_agent_resume_text.py").read_text(encoding="utf-8").splitlines()
        index = next(i for i, line in enumerate(lines) if line.startswith("def neo_agent_resume_text"))
        self.assertIn("責務", json.loads(lines[index - 1][1:].strip()))


if __name__ == "__main__":
    unittest.main()
