import json
import math
import os
import unittest

from neo_eval_score_text_u9374 import neo_eval_score_text_u9374

_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "neo_eval_score_text_u9374.py")


class NeoEvalScoreTextU9374Test(unittest.TestCase):
    def test_score_text(self):
        self.assertEqual(neo_eval_score_text_u9374(0.0), "0.0 点")
        self.assertEqual(neo_eval_score_text_u9374(100.0), "100.0 点")
        self.assertEqual(neo_eval_score_text_u9374(87.36), "87.4 点")

    def test_out_of_range_is_value_error(self):
        for score in (-0.1, 100.1, math.nan):
            with self.assertRaises(ValueError):
                neo_eval_score_text_u9374(score)

    def test_non_float_is_type_error(self):
        for score in (50, "50.0", None):
            with self.assertRaises(TypeError):
                neo_eval_score_text_u9374(score)

    def test_bool_is_type_error(self):
        for score in (True, False):
            with self.assertRaises(TypeError):
                neo_eval_score_text_u9374(score)

    def test_comment_rules(self):
        with open(_PATH, encoding="utf-8") as f:
            lines = f.read().splitlines()
        self.assertEqual(lines[0], "# 判断: 純粋関数。副作用なし。")
        idx = lines.index("def neo_eval_score_text_u9374(score):")
        self.assertTrue(lines[idx - 1].startswith("# {"))
        data = json.loads(lines[idx - 1][1:])
        self.assertEqual(set(data), {"責務", "処理", "引数", "戻り値", "エラー"})


if __name__ == "__main__":
    unittest.main()
