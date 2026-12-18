# neo_agent_resume_check（U9270）の試験。標準ライブラリの unittest だけを使う。
# {"責務":"再開段階と手順数の比較、負の値と型違いの拒否、JSON風コメントの読めることを試験する"}
import json
import unittest
from pathlib import Path

from neo_agent_resume_check import neo_agent_resume_check


class NeoAgentResumeCheckTest(unittest.TestCase):
    # 正常系: 段階が手順数未満なら ok

    def test_stage_below_total_is_ok(self):
        self.assertEqual(neo_agent_resume_check(0, 3), {"ok": True, "problems": []})
        self.assertEqual(neo_agent_resume_check(2, 3), {"ok": True, "problems": []})

    # 異常系: 段階が手順数以上なら problems に入る

    def test_stage_equal_total_is_problem(self):
        self.assertEqual(
            neo_agent_resume_check(3, 3),
            {"ok": False, "problems": ["再開段階が手順数以上です"]},
        )

    def test_stage_over_total_is_problem(self):
        self.assertFalse(neo_agent_resume_check(5, 3)["ok"])

    # 範囲外と型違い

    def test_negative_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            neo_agent_resume_check(-1, 3)
        with self.assertRaises(ValueError):
            neo_agent_resume_check(0, -1)

    def test_bool_and_str_raise_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_resume_check(False, 3)
        with self.assertRaises(TypeError):
            neo_agent_resume_check(1, "3")

    # JSON風コメントが、# を外すと json.loads で読めること

    def test_json_comment_is_valid(self):
        lines = Path(__file__).with_name("neo_agent_resume_check.py").read_text(encoding="utf-8").splitlines()
        index = next(i for i, line in enumerate(lines) if line.startswith("def neo_agent_resume_check"))
        self.assertIn("責務", json.loads(lines[index - 1][1:].strip()))


if __name__ == "__main__":
    unittest.main()
