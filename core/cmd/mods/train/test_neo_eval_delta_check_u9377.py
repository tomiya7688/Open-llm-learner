import json
import os
import unittest

from neo_eval_delta_check_u9377 import neo_eval_delta_check_u9377


class NeoEvalDeltaCheckU9377Test(unittest.TestCase):
    def test_範囲内は_ok(self):
        self.assertEqual(neo_eval_delta_check_u9377(0.0), {"ok": True, "problems": []})

    def test_下限と上限は範囲内(self):
        self.assertTrue(neo_eval_delta_check_u9377(-50.0)["ok"])
        self.assertTrue(neo_eval_delta_check_u9377(50.0)["ok"])

    def test_上限超過はproblemsに入る(self):
        result = neo_eval_delta_check_u9377(50.5)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_下限未満はproblemsに入る(self):
        result = neo_eval_delta_check_u9377(-50.1)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_NaNは範囲外としてproblemsに入る(self):
        result = neo_eval_delta_check_u9377(float("nan"))
        self.assertFalse(result["ok"])

    def test_int_bool_strは型違いでTypeError(self):
        for bad in (1, True, "0.0", None):
            with self.assertRaises(TypeError):
                neo_eval_delta_check_u9377(bad)

    def test_JSON風コメントが読める(self):
        path = os.path.join(os.path.dirname(__file__), "neo_eval_delta_check_u9377.py")
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        self.assertEqual(lines[0], "# 判断: 純粋関数。副作用なし。")
        comment = [ln for ln in lines if ln.startswith("# {")]
        self.assertEqual(len(comment), 1)
        data = json.loads(comment[0][2:])
        self.assertEqual(set(data), {"責務", "処理", "引数", "戻り値", "エラー"})


if __name__ == "__main__":
    unittest.main()
