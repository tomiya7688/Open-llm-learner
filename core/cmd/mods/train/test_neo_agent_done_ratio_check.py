# neo_agent_done_ratio_check（U9266）の試験。標準ライブラリの unittest だけを使う。
# {"責務":"完了数と全体の手順数の比較、型と範囲の拒否、JSON風コメントの読めることを試験する"}
import json
import unittest
from pathlib import Path

from neo_agent_done_ratio_check import neo_agent_done_ratio_check


class NeoAgentDoneRatioCheckTest(unittest.TestCase):
    # 正常系: 完了数が全体以下なら ok

    def test_zero_done_is_ok(self):
        self.assertEqual(neo_agent_done_ratio_check(0, 3), {"ok": True, "problems": []})

    def test_done_equal_total_is_ok(self):
        self.assertEqual(neo_agent_done_ratio_check(3, 3), {"ok": True, "problems": []})

    # 異常系: 完了数が全体を超えたら problems に入る

    def test_done_over_total_is_problem(self):
        self.assertEqual(
            neo_agent_done_ratio_check(4, 3),
            {"ok": False, "problems": ["完了数が全体を超えています"]},
        )

    # 範囲外と型違い

    def test_negative_done_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_agent_done_ratio_check(-1, 3)

    def test_total_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_agent_done_ratio_check(0, 0)

    def test_bool_and_str_raise_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_done_ratio_check(True, 3)
        with self.assertRaises(TypeError):
            neo_agent_done_ratio_check(1, "3")

    # JSON風コメントが、# を外すと json.loads で読めること

    def test_json_comment_is_valid(self):
        lines = Path(__file__).with_name("neo_agent_done_ratio_check.py").read_text(encoding="utf-8").splitlines()
        index = next(i for i, line in enumerate(lines) if line.startswith("def neo_agent_done_ratio_check"))
        self.assertIn("責務", json.loads(lines[index - 1][1:].strip()))


if __name__ == "__main__":
    unittest.main()
