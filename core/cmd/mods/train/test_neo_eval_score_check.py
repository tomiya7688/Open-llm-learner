import json
import math
import os
import unittest

from neo_eval_score_check import neo_eval_score_check

_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "neo_eval_score_check.py")


class NeoEvalScoreCheckTest(unittest.TestCase):
    def test_in_range_is_ok(self):
        for score in (0.0, 50.0, 100.0):
            self.assertEqual(neo_eval_score_check(score), {"ok": True, "problems": []})

    def test_out_of_range_goes_to_problems(self):
        for score in (-0.5, 100.5, math.nan):
            result = neo_eval_score_check(score)
            self.assertFalse(result["ok"])
            self.assertEqual(len(result["problems"]), 1)

    def test_int_and_bool_are_type_error(self):
        for score in (50, True, "50.0"):
            with self.assertRaises(TypeError):
                neo_eval_score_check(score)

    def test_comment_rules(self):
        with open(_PATH, encoding="utf-8") as f:
            lines = f.read().splitlines()
        self.assertEqual(lines[0], "# 判断: 純粋関数。副作用なし。")
        idx = lines.index("def neo_eval_score_check(score):")
        self.assertTrue(lines[idx - 1].startswith("# {"))
        data = json.loads(lines[idx - 1][1:])
        self.assertEqual(set(data), {"責務", "処理", "引数", "戻り値", "エラー"})


if __name__ == "__main__":
    unittest.main()
